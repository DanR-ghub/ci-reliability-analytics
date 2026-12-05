"""Raw files of the rerun study.

Each collection of one workflow gets its own folder, data/raw/<owner>-<name>/<start>--<end>/, with one JSON Lines
file per table. A new collection adds a folder and never changes an earlier one.
"""

import gzip
import json
from pathlib import Path

from ingest_github import parse_utc

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
STUDY = RAW / "study"
STUDY_FILES = ("recovery_times", "failed_jobs", "unstarted_runs")
# The columns of each file with their DuckDB types. DuckDB reads the files with exactly these types.
COLUMNS = {
    "cohorts": {
        "repository": "VARCHAR", "workflow_id": "BIGINT", "window_start": "TIMESTAMPTZ", "window_end": "TIMESTAMPTZ",
        "attempt_start_cutoff": "TIMESTAMPTZ", "collection_started_at": "TIMESTAMPTZ",
        "collection_finished_at": "TIMESTAMPTZ", "listed_runs": "BIGINT",
    },
    "runs": {
        "repository": "VARCHAR", "workflow_id": "BIGINT", "run_id": "BIGINT", "event": "VARCHAR", "status": "VARCHAR",
        "conclusion": "VARCHAR", "created_at": "TIMESTAMPTZ", "run_started_at": "TIMESTAMPTZ",
        "latest_attempt": "INTEGER", "by_bot": "BOOLEAN",
    },
    "attempts": {
        "repository": "VARCHAR", "workflow_id": "BIGINT", "run_id": "BIGINT", "run_attempt": "INTEGER",
        "status": "VARCHAR", "conclusion": "VARCHAR", "run_started_at": "TIMESTAMPTZ", "by_bot": "BOOLEAN",
        "has_job_listing": "BOOLEAN",
    },
    "jobs": {
        "repository": "VARCHAR", "workflow_id": "BIGINT", "run_id": "BIGINT", "run_attempt": "INTEGER",
        "job_id": "BIGINT", "name": "VARCHAR", "labels": "VARCHAR[]", "status": "VARCHAR", "conclusion": "VARCHAR",
        "started_at": "TIMESTAMPTZ", "completed_at": "TIMESTAMPTZ",
    },
}
TABLES = tuple(COLUMNS)


def utc(value):
    return None if value is None else f"{parse_utc(value):%Y-%m-%dT%H:%M:%SZ}"


def batch_folder(repository, window, root=RAW):
    return root / repository.lower().replace("/", "-") / f"{window['start'][:10]}--{window['end'][:10]}"


def batch_folders(root=RAW):
    return sorted(path.parent for path in root.glob("*/*/cohorts.jsonl.gz"))


def write_lines(path, rows):
    content = "".join(json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n" for row in rows)
    path.write_bytes(gzip.compress(content.encode("utf-8"), compresslevel=9, mtime=0))


def read_lines(path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def snapshot_rows(snapshot):
    """Split a collected snapshot into the rows of each table, and check that every record belongs where it says."""
    if snapshot["schema_version"] != 1:
        raise ValueError("Unsupported snapshot version")
    repository, workflow = snapshot["repository"], snapshot["workflow_id"]
    window, listing = snapshot["window"], snapshot["enumerations"]["after"]
    key = {"repository": repository, "workflow_id": workflow}
    cohorts = [{**key, "window_start": utc(window["start"]), "window_end": utc(window["end"]),
                "attempt_start_cutoff": utc(window["attempt_start_cutoff"]),
                "collection_started_at": utc(listing.get("started_at")),
                "collection_finished_at": utc(listing.get("finished_at")), "listed_runs": listing.get("listed_runs")}]
    runs = []
    for run in listing["runs"]:
        if run["workflow_id"] != workflow:
            raise ValueError(f"Run {run['id']} belongs to a different workflow")
        runs.append({**key, "run_id": run["id"], "event": run.get("event"), "status": run["status"],
                     "conclusion": run["conclusion"], "created_at": utc(run["created_at"]),
                     "run_started_at": utc(run.get("run_started_at")), "latest_attempt": run["run_attempt"],
                     "by_bot": run.get("by_bot")})
    attempts, jobs, seen = [], [], set()
    for history in snapshot["histories"]:
        run_id = history["run"]["id"]
        if history["run"]["workflow_id"] != workflow or run_id in seen:
            raise ValueError(f"Unexpected or repeated history for run {run_id}")
        seen.add(run_id)
        for item in history["attempts"]:
            attempt, listed = item["attempt"], item.get("jobs")
            if attempt["id"] != run_id:
                raise ValueError(f"Attempt belongs to a different run than {run_id}")
            number = attempt["run_attempt"]
            attempts.append({**key, "run_id": run_id, "run_attempt": number, "status": attempt["status"],
                             "conclusion": attempt["conclusion"], "run_started_at": utc(attempt["run_started_at"]),
                             "by_bot": attempt.get("by_bot"), "has_job_listing": listed is not None})
            for job in listed or ():
                if job["run_id"] != run_id:
                    raise ValueError(f"Job {job['id']} belongs to a different run than {run_id}")
                jobs.append({**key, "run_id": run_id, "run_attempt": number, "job_id": job["id"],
                             "name": job.get("name"), "labels": job.get("labels"), "status": job["status"],
                             "conclusion": job["conclusion"], "started_at": utc(job.get("started_at")),
                             "completed_at": utc(job.get("completed_at"))})
    order = {"runs": ("run_id",), "attempts": ("run_id", "run_attempt"), "jobs": ("run_id", "run_attempt", "job_id")}
    rows = {"cohorts": cohorts, "runs": runs, "attempts": attempts, "jobs": jobs}
    for table, fields in order.items():
        rows[table].sort(key=lambda row: tuple(row[field] for field in fields))
    return rows


def write_batch(snapshot, root=RAW):
    """Write a collected snapshot as one folder of JSON Lines files and return the folder."""
    folder = batch_folder(snapshot["repository"], snapshot["window"], root)
    folder.mkdir(parents=True, exist_ok=True)
    for table, rows in snapshot_rows(snapshot).items():
        write_lines(folder / f"{table}.jsonl.gz", rows)
    return folder


def read_snapshot(path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        return json.load(file)


def read_batch(folder):
    return {table: read_lines(folder / f"{table}.jsonl.gz") for table in TABLES}


def load_table(db, table, paths, target, where="true"):
    """Load JSON Lines files into the columns of a table with DuckDB, reading each column with its declared type.

    Repository names are compared in lower case, as GitHub compares them.
    """
    names = [row[0] for row in db.execute(
        "select column_name from duckdb_columns() where schema_name || '.' || table_name = ? order by column_index",
        [target]).fetchall()]
    select = ", ".join("lower(repository) as repository" if name == "repository" else name for name in names)
    columns = ", ".join(f"'{name}': '{kind}'" for name, kind in COLUMNS[table].items())
    db.execute(f"""
        insert into {target} by name
        select {select}
        from read_json(?, format = 'newline_delimited', columns = {{{columns}}})
        where {where}
    """, [[str(path) for path in paths]])
