"""Embed the verified rerun cohort and its source rows in the offline Power BI model."""

import argparse
import base64
import gzip
import hashlib
import json
import zlib
from datetime import datetime, timezone
from pathlib import Path
from textwrap import wrap

import duckdb

from export_powerbi_pilot import EXPRESSION, ROOT, m_text, replace_expression


COHORTS = ROOT / "data/cohorts"
MANIFEST = COHORTS / "phase-2-2026-09-28--2026-11-23-validation.json"
WORKFLOW_LABELS = {73: "TypeScript", 6794244: "Guava", 12764968: "Docker Compose"}
SCHEMA = {
    "RerunWorkflows": (
        ("Workflow Key", "text"), ("Workflow", "text"), ("Repository", "text"), ("Workflow ID", "text"),
        ("Window Start UTC", "datetime"), ("Window End UTC", "datetime"), ("Cutoff UTC", "datetime"),
    ),
    "RerunRuns": (
        ("Workflow Key", "text"), ("Run Key", "text"), ("Run ID", "text"), ("Created UTC", "datetime"),
        ("Trigger", "text"), ("First Conclusion", "text"), ("Eligibility", "text"),
        ("Initially Failed", "logical"), ("Rerun Initial Failure", "logical"), ("Recovered", "logical"),
        ("Observed Attempts", "whole"), ("Run URL", "text"),
    ),
    "RerunAttempts": (
        ("Run Key", "text"), ("Attempt Key", "text"), ("Run ID", "text"), ("Attempt", "whole"),
        ("Started UTC", "datetime"), ("Status", "text"), ("Conclusion", "text"), ("Job Listing", "text"),
        ("Job Count", "whole"), ("Qualifying Rerun", "logical"),
    ),
    "RerunJobs": (
        ("Attempt Key", "text"), ("Run ID", "text"), ("Attempt", "whole"), ("Job ID", "text"),
        ("Status", "text"), ("Conclusion", "text"), ("Started UTC", "datetime"), ("Completed UTC", "datetime"),
        ("Start Attribution", "text"), ("Duration Review", "text"), ("Counted Seconds", "whole"),
    ),
}


def utc_text(value):
    if value is None:
        return None
    if isinstance(value, str):
        value = datetime.fromisoformat(value)
    if value.utcoffset() is None:
        raise ValueError(f"Expected a timezone-aware timestamp: {value}")
    return value.astimezone(timezone.utc).replace(tzinfo=None).isoformat()


def capture_entries(manifest_path):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for entry in manifest["workflows"]:
        path = manifest_path.parent / entry["snapshot"]
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise ValueError(f"Snapshot digest does not match the manifest: {path.name}")
        yield json.loads(gzip.decompress(content))


def export_rows(db, manifest_path):
    windows = {(repo, workflow): bounds for repo, workflow, *bounds in db.execute("""
        select repository, workflow_id, window_start, window_end, attempt_start_cutoff from rerun_input.cohorts
    """).fetchall()}
    runs = {tuple(row[:3]): row[3:] for row in db.execute("""
        select repository, workflow_id, run_id, created_at, first_conclusion, eligibility, initially_failed,
               rerun_initial_failure, recovered, observed_attempts
        from analytics.rerun_run_outcomes
    """).fetchall()}
    attempts = {tuple(row[:4]): row[4:] for row in db.execute("""
        select a.repository, a.workflow_id, a.run_id, a.run_attempt, a.run_started_at, a.status, a.conclusion,
               a.has_job_listing, r.eligibility = 'eligible' and a.run_attempt > 1
                   and coalesce(a.run_started_at < c.attempt_start_cutoff, false)
        from rerun_input.attempts a
        join analytics.rerun_run_outcomes r using (repository, workflow_id, run_id)
        join rerun_input.cohorts c using (repository, workflow_id)
    """).fetchall()}
    durations = {tuple(row[:5]): row[5:] for row in db.execute("""
        select repository, workflow_id, run_id, run_attempt, job_id, status, conclusion, started_at, completed_at,
               start_attribution, duration_exclusion, job_execution_seconds
        from analytics.rerun_job_outcomes
    """).fetchall()}
    rows = {name: [] for name in SCHEMA}
    for source in capture_entries(manifest_path):
        repository, workflow = source["repository"], source["workflow_id"]
        source_key = (repository.lower(), workflow)
        workflow_key = f"{source_key[0]}/{workflow}"
        bounds = [utc_text(value) for value in windows.pop(source_key)]
        if bounds != [utc_text(source["window"][key]) for key in ("start", "end", "attempt_start_cutoff")]:
            raise ValueError(f"Database and snapshot use different windows for {workflow_key}")
        rows["RerunWorkflows"].append([workflow_key, WORKFLOW_LABELS[workflow], repository, str(workflow), *bounds])

        for run in source["enumerations"]["after"]["runs"]:
            run_id = run["id"]
            run_key = f"{workflow_key}/{run_id}"
            created, first, eligibility, failed, rerun, recovered, observed = runs.pop((*source_key, run_id))
            if utc_text(created) != utc_text(run["created_at"]):
                raise ValueError(f"Database and snapshot use different creation times for {run_key}")
            run_url = f"https://github.com/{repository}/actions/runs/{run_id}"
            rows["RerunRuns"].append([workflow_key, run_key, str(run_id), utc_text(created),
                                     run["event"], first, eligibility, failed, rerun, recovered, observed, run_url])

        for history in source["histories"]:
            run_id = history["run"]["id"]
            run_key = f"{workflow_key}/{run_id}"
            for item in history["attempts"]:
                item_attempt = item["attempt"]
                number = item_attempt["run_attempt"]
                attempt_key = f"{run_key}/{number}"
                sql_key = (*source_key, run_id, number)
                started, status, conclusion, has_listing, qualifying = attempts.pop(sql_key)
                jobs = item["jobs"]
                if (utc_text(started), status, conclusion, has_listing) != (
                    utc_text(item_attempt["run_started_at"]), item_attempt["status"],
                    item_attempt["conclusion"], jobs is not None,
                ):
                    raise ValueError(f"Database and snapshot disagree on attempt {attempt_key}")
                job_count = len(jobs) if has_listing else None
                listing = "Missing" if not has_listing else "Available" if jobs else "Empty"
                rows["RerunAttempts"].append([run_key, attempt_key, str(run_id), number, utc_text(started), status,
                                             conclusion, listing, job_count, qualifying])
                for job in jobs or ():
                    job_id = job["id"]
                    job_status = job["status"]
                    job_conclusion = job["conclusion"]
                    job_start = utc_text(job["started_at"])
                    job_end = utc_text(job["completed_at"])
                    attribution, review, seconds = None, "Outside rerun KPI", None
                    if qualifying:
                        s, c, began, ended, attribution, exclusion, seconds = durations.pop((*sql_key, job_id))
                        if (s, c, utc_text(began), utc_text(ended)) != (job_status, job_conclusion, job_start, job_end):
                            raise ValueError(f"Database and snapshot disagree on job {attempt_key}/{job_id}")
                        review = exclusion or "Counted"
                    rows["RerunJobs"].append([attempt_key, str(run_id), number, str(job_id), job_status,
                                             job_conclusion, job_start, job_end, attribution, review, seconds])
    if any((windows, runs, attempts, durations)):
        raise ValueError("Some database rows were absent from the source snapshots")
    return rows


def embed_expressions(tables, destination):
    for name, columns in SCHEMA.items():
        body = json.dumps(tables[name], ensure_ascii=True, separators=(",", ":")).encode("utf-8")
        compressed = zlib.compressobj(level=9, wbits=-15)
        encoded = base64.b64encode(compressed.compress(body) + compressed.flush()).decode("ascii")
        chunks = ",\n".join(f"\t\t\t\t{m_text(chunk)}" for chunk in wrap(encoded, 8192, break_on_hyphens=False))
        names = ", ".join(m_text(column) for column, _ in columns)
        types = ", ".join(
            "{" + m_text(column) + ", " + ("Int64.Type" if kind == "whole" else f"type {kind}") + "}"
            for column, kind in columns
        )
        replace_expression(
            destination,
            name,
            "\t\tlet\n"
            "\t\t\tEncoded = Text.Combine({\n" + chunks + "\n\t\t\t}),\n"
            "\t\t\tValues = Json.Document(Binary.Decompress(Binary.FromText(Encoded, BinaryEncoding.Base64), Compression.Deflate)),\n"
            f"\t\t\tRows = Table.FromRows(Values, {{{names}}}),\n"
            f'\t\t\tTyped = Table.TransformColumnTypes(Rows, {{{types}}}, "en-US")\n'
            "\t\tin\n"
            "\t\t\tTyped\n",
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="DuckDB database produced by scripts/run_rerun_kpis.py")
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        rows = export_rows(db, args.manifest)
    embed_expressions(rows, EXPRESSION)
    print("Embedded " + ", ".join(f"{len(values):,} {name}" for name, values in rows.items()))


if __name__ == "__main__":
    main()
