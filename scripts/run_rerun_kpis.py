"""Build dbt rerun metrics from normalized Actions cohort snapshots."""

import argparse
import gzip
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from ingest_github import parse_utc
from run_pilot import ROOT, build_dbt
from write_manifest import read_manifest, verify


INPUT_SCHEMA = """
create schema rerun_input;
create table rerun_input.cohorts (
    repository varchar,
    workflow_id bigint,
    window_start timestamptz not null,
    window_end timestamptz not null,
    attempt_start_cutoff timestamptz not null,
    primary key (repository, workflow_id),
    check (window_start < window_end)
);
create table rerun_input.runs (
    repository varchar,
    workflow_id bigint,
    run_id bigint,
    created_at timestamptz not null,
    status varchar,
    conclusion varchar,
    latest_attempt integer,
    primary key (repository, workflow_id, run_id)
);
create table rerun_input.attempts (
    repository varchar not null,
    workflow_id bigint not null,
    run_id bigint not null,
    run_attempt integer not null,
    run_started_at timestamptz,
    status varchar,
    conclusion varchar,
    has_job_listing boolean not null,
    by_bot boolean
);
create table rerun_input.jobs (
    repository varchar,
    workflow_id bigint,
    run_id bigint,
    run_attempt integer,
    job_id bigint,
    name varchar,
    labels varchar[],
    status varchar,
    conclusion varchar,
    started_at timestamptz,
    completed_at timestamptz,
    primary key (repository, workflow_id, run_id, run_attempt, job_id)
);
create table rerun_input.recovery_times (
    repository varchar,
    run_id bigint,
    green_attempt integer,
    failed_at timestamptz,
    green_at timestamptz,
    primary key (repository, run_id)
);
create table rerun_input.failed_jobs (
    repository varchar,
    run_id bigint,
    job_id bigint,
    name varchar,
    seconds bigint,
    primary key (repository, job_id)
);
create table rerun_input.raw_files (
    path varchar primary key,
    source varchar not null,
    collected_at timestamptz not null,
    sha256 varchar not null
);
create table rerun_input.unstarted_runs (
    repository varchar,
    run_id bigint,
    primary key (repository, run_id)
);
"""
STUDY_FILES = ("recovery_times", "failed_jobs", "unstarted_runs")

ROW_TYPES = {
    "runs": {"run_id": "BIGINT", "created_at": "TIMESTAMPTZ", "status": "VARCHAR", "conclusion": "VARCHAR",
             "latest_attempt": "INTEGER"},
    "attempts": {"run_id": "BIGINT", "run_attempt": "INTEGER", "run_started_at": "TIMESTAMPTZ", "status": "VARCHAR",
                 "conclusion": "VARCHAR", "has_job_listing": "BOOLEAN", "by_bot": "BOOLEAN"},
    "jobs": {"run_id": "BIGINT", "run_attempt": "INTEGER", "job_id": "BIGINT", "name": "VARCHAR",
             "labels": ["VARCHAR"], "status": "VARCHAR", "conclusion": "VARCHAR", "started_at": "TIMESTAMPTZ",
             "completed_at": "TIMESTAMPTZ"},
}


def utc(value):
    return None if value is None else parse_utc(value).isoformat()


def insert_rows(db, table, workflow, rows):
    # One JSON value loads much faster than binding each value separately.
    if rows:
        db.execute(f"""
            insert into rerun_input.{table} by name
            select ? as repository, ? as workflow_id,
                unnest(from_json_strict(?, ?), recursive := true)
        """, [*workflow, json.dumps(rows), json.dumps([ROW_TYPES[table]])])


def load_snapshot(db, path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        snapshot = json.load(file)
    if snapshot["schema_version"] != 1:
        raise ValueError(f"Unsupported cohort snapshot version in {path.name}")
    workflow = (snapshot["repository"].lower(), snapshot["workflow_id"])
    window = snapshot["window"]
    bounds = tuple(parse_utc(window[field]) for field in ("start", "end", "attempt_start_cutoff"))
    db.execute("insert into rerun_input.cohorts values (?, ?, ?, ?, ?)", (*workflow, *bounds))
    run_rows = []
    for run in snapshot["enumerations"]["after"]["runs"]:
        if run["workflow_id"] != workflow[1]:
            raise ValueError(f"Run {run['id']} belongs to a different workflow")
        run_rows.append(dict(run_id=run["id"], created_at=utc(run["created_at"]), status=run["status"],
                             conclusion=run["conclusion"], latest_attempt=run["run_attempt"]))
    insert_rows(db, "runs", workflow, run_rows)

    attempt_rows, job_rows = [], []
    history_ids = set()
    for history in snapshot["histories"]:
        run = history["run"]
        run_id = run["id"]
        if run["workflow_id"] != workflow[1] or run_id in history_ids:
            raise ValueError(f"Unexpected or repeated history for run {run_id}")
        history_ids.add(run_id)
        for item in history["attempts"]:
            attempt = item["attempt"]
            if attempt["id"] != run_id:
                raise ValueError(f"Attempt belongs to a different run than {run_id}")
            number = attempt["run_attempt"]
            jobs = item.get("jobs")
            attempt_rows.append(dict(
                run_id=run_id, run_attempt=number, run_started_at=utc(attempt["run_started_at"]),
                status=attempt["status"], conclusion=attempt["conclusion"],
                has_job_listing=jobs is not None, by_bot=attempt.get("by_bot"),
            ))
            if number > 1:
                for job in jobs or ():
                    if job["run_id"] != run_id:
                        raise ValueError(f"Job {job['id']} belongs to a different run than {run_id}")
                    job_rows.append(dict(
                        run_id=run_id, run_attempt=number, job_id=job["id"], name=job.get("name"),
                        labels=job.get("labels"), status=job["status"],
                        conclusion=job["conclusion"],
                        started_at=utc(job.get("started_at")), completed_at=utc(job.get("completed_at")),
                    ))
    insert_rows(db, "attempts", workflow, attempt_rows)
    insert_rows(db, "jobs", workflow, job_rows)


def record_raw_file(db, row):
    if row is not None:
        db.execute("insert into rerun_input.raw_files values (?, ?, ?, ?)",
                   [row["path"], row["source"], parse_utc(row["collected_at"]), row["sha256"]])


def build_kpis(snapshots, output):
    if output.suffix.lower() != ".duckdb" or output == ROOT / "data/local/pilot.duckdb":
        raise ValueError("Choose a separate .duckdb output for rerun analysis")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="rerun-kpis-", dir=output.parent) as directory:
        scratch = Path(directory)
        database = scratch / output.name
        with duckdb.connect(str(database)) as db:
            db.execute("set timezone = 'UTC'")
            db.execute(INPUT_SCHEMA)
            manifest = read_manifest()
            db.begin()
            for path in snapshots:
                record_raw_file(db, verify(path, manifest))
                load_snapshot(db, path)
            for name in STUDY_FILES:
                path = ROOT / f"rerun_study/{name}.csv"
                record_raw_file(db, verify(path, manifest))
                db.execute(f"insert into rerun_input.{name} select * from read_csv(?)", [str(path)])
            db.commit()
            recorded = db.execute("select count(*) from rerun_input.raw_files").fetchone()[0]
        variables = {"rerun_kpis": True}
        build_dbt(database, scratch, selection="tag:rerun_kpis", variables=variables)
        if recorded:
            # Only warns until the monthly refresh exists.
            build_dbt(database, scratch, selection="source:rerun_input.raw_files", variables=variables,
                      command=("source", "freshness"))
        os.replace(database, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="*", type=Path,
                        help="One normalized .json.gz snapshot per workflow. Default: every project in the rerun study.")
    parser.add_argument("--output", type=Path, default=ROOT / "data/local/rerun-kpis.duckdb")
    args = parser.parse_args()
    output = args.output.resolve()
    build_kpis(args.snapshot or sorted((ROOT / "data/cohorts").glob("*-pull-requests-*.json.gz")), output)
    print(f"Verified metrics and run outcomes in {output}")


if __name__ == "__main__":
    main()
