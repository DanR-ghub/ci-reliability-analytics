"""Verify ingestion modes against the same captured Actions records."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
import sys
from pathlib import Path

import duckdb

from ingest_github import ingest, is_loadable_job, parse_utc

TABLE_KEYS = {
    "runs": "fixture, run_id",
    "attempts": "fixture, run_id, run_attempt",
    "jobs": "fixture, run_id, run_attempt, job_id",
}


class CapturedActions:
    def __init__(self, snapshot):
        if snapshot["schema_version"] != 1:
            raise ValueError("Unsupported cohort snapshot version")
        self.workflow_id = snapshot["workflow_id"]
        self.runs = {}
        self.attempts = {}
        self.loaded_jobs = 0
        self.excluded_jobs = []
        self.excluded_job_details = []
        for record in snapshot["histories"]:
            run = record["run"]
            run_id = run["id"]
            if run_id in self.runs:
                raise ValueError(f"Duplicate captured run {run_id}")
            self.runs[run_id] = run
            numbered = [row["attempt"]["run_attempt"] for row in record["attempts"]]
            if numbered != list(range(1, run["run_attempt"] + 1)):
                raise ValueError(f"Incomplete captured attempts for run {run_id}")
            for row in record["attempts"]:
                attempt, jobs = row["attempt"], row["jobs"]
                key = (run_id, attempt["run_attempt"])
                if not isinstance(jobs, list):
                    raise ValueError(f"No captured job listing for attempt {key}")
                if attempt["id"] != run_id or any(job["run_id"] != run_id for job in jobs):
                    raise ValueError(f"Mismatched captured run ID for attempt {key}")
                if len({job["id"] for job in jobs}) != len(jobs):
                    raise ValueError(f"Duplicate captured job for attempt {key}")
                for job in jobs:
                    if is_loadable_job(job):
                        self.loaded_jobs += 1
                    else:
                        self.excluded_jobs.append({
                            "run_id": run_id, "run_attempt": attempt["run_attempt"], "job_id": job["id"],
                            "status": job["status"], "conclusion": job["conclusion"],
                        })
                        timestamps = (job["started_at"], job["completed_at"])
                        self.excluded_job_details.append((*key, job["id"], job["status"], job["conclusion"],
                                                          *(parse_utc(t) if t else None for t in timestamps)))
                self.attempts[key] = (attempt, jobs)

    def completed_runs(self, _source_url, workflow_id, start, end):
        if workflow_id != self.workflow_id:
            raise ValueError("Snapshot belongs to a different workflow")
        return (run for run in self.runs.values() if start <= parse_utc(run["created_at"]) < end)

    def attempt(self, _source_url, run_id, number):
        return self.attempts[run_id, number][0]

    def jobs(self, _source_url, run_id, number):
        return self.attempts[run_id, number][1]


def fingerprint(database):
    results = {}
    with duckdb.connect(str(database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        if db.execute("select pending_mode from ingestion.progress").fetchone()[0] is not None:
            raise ValueError(f"Batch incomplete in {database.name}")
        for table, key in TABLE_KEYS.items():
            rows = db.execute(f"select * from raw.{table} order by {key}")
            checksum = hashlib.sha256()
            count = 0
            while batch := rows.fetchmany(2048):
                count += len(batch)
                for row in batch:
                    checksum.update((json.dumps(row, separators=(",", ":"), default=str) + "\n").encode())
            results[table] = {"rows": count, "sha256": checksum.hexdigest()}
    return results


def stored_job_exclusions(database):
    with duckdb.connect(str(database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        return db.execute(
            """select run_id, run_attempt, job_id, status, conclusion, started_at, completed_at
            from ingestion.job_exclusions order by run_id, run_attempt, job_id"""
        ).fetchall()


def by_run_id(rows):
    index = {row["id"]: row for row in rows}
    if len(index) != len(rows):
        raise ValueError("Duplicate run ID in API enumeration")
    return index


def compare_indexes(before, after):
    return {
        "added_run_ids": sorted(after.keys() - before.keys()),
        "removed_run_ids": sorted(before.keys() - after.keys()),
        "changed_run_ids": sorted(key for key in before.keys() & after.keys() if before[key] != after[key]),
    }


def coverage(snapshot, api, start, end):
    indexes = snapshot["enumerations"]
    before, completed, after = [by_run_id(indexes[key]["runs"]) for key in ("before", "completed", "after")]
    for index in (before, completed, after):
        if any(run["workflow_id"] != api.workflow_id or not start <= parse_utc(run["created_at"]) < end
               for run in index.values()):
            raise ValueError("API enumeration contains runs outside the workflow or window")
    missing = snapshot["unavailable_run_ids"]
    if set(missing) != completed.keys() - api.runs.keys() or any(
        completed.get(run_id) != run for run_id, run in api.runs.items()
    ):
        raise ValueError("Captured histories and unavailable runs do not reconcile with the completed index")

    cutoff = parse_utc(snapshot["window"]["attempt_start_cutoff"])
    starts = Counter()
    no_jobs = Counter()
    job_occurrences = Counter()
    for record in snapshot["histories"]:
        for row in record["attempts"]:
            attempt = row["attempt"]
            if attempt["run_started_at"] is None:
                timing = "unknown_start"
            elif parse_utc(attempt["run_started_at"]) >= cutoff:
                timing = "at_or_after_cutoff"
            else:
                timing = "before_cutoff"
            starts[("first_" if attempt["run_attempt"] == 1 else "later_") + timing] += 1
            if not row["jobs"]:
                no_jobs[attempt["conclusion"] or "unknown"] += 1
            job_occurrences.update((attempt["id"], job["id"]) for job in row["jobs"])

    return {
        "independent_before_by_status": dict(Counter(run["status"] for run in before.values())),
        "independent_after_by_status": dict(Counter(run["status"] for run in after.values())),
        "independent_before_by_event": dict(Counter(run["event"] for run in before.values())),
        "independent_week_counts": {
            key: [week["count"] for week in indexes[key]["weeks"]] for key in ("before", "after")
        },
        "completed_index_runs": len(completed),
        "completed_index_attempts_expected": sum(run["run_attempt"] for run in completed.values()),
        "completed_index_vs_before_completed": compare_indexes(
            {key: run for key, run in before.items() if run["status"] == "completed"}, completed
        ),
        "completed_index_vs_after_completed": compare_indexes(
            {key: run for key, run in after.items() if run["status"] == "completed"}, completed
        ),
        "before_vs_after": compare_indexes(before, after),
        "unavailable_run_ids": missing,
        "attempts_by_cutoff": {
            f"{group}_{timing}": starts[f"{group}_{timing}"]
            for group in ("first", "later") for timing in ("before_cutoff", "at_or_after_cutoff", "unknown_start")
        },
        "successful_empty_job_listings_by_attempt_conclusion": dict(no_jobs),
        "job_ids_listed_in_multiple_attempts_of_the_same_run": sum(count > 1 for count in job_occurrences.values()),
    }


def replay(snapshot, destination):
    if destination.exists() and any(destination.iterdir()):
        raise ValueError("Choose an empty output directory for the three replay databases")
    start, end = [parse_utc(snapshot["window"][field]) for field in ("start", "end")]
    midpoint = start + (end - start) // 2
    if not start < midpoint < end:
        raise ValueError("The capture window must contain two non-empty intervals")
    api = CapturedActions(snapshot)
    observed = coverage(snapshot, api, start, end)
    repository, workflow = snapshot["repository"], snapshot["workflow_id"]
    incremental, backfill, rebuild = [destination / f"{mode}.duckdb"
                                     for mode in ("incremental", "backfill", "rebuild")]

    def load(database, mode, since, until):
        changed, _, _ = ingest(database, api, repository, workflow, mode, since, until)
        return changed

    print("Replaying the incremental bootstrap and continuation", file=sys.stderr)
    prefix = load(incremental, "incremental", start, midpoint)
    suffix = load(incremental, "incremental", None, end)
    print("Replaying the backfill and its idempotency check", file=sys.stderr)
    backfill_seed = load(backfill, "incremental", midpoint, end)
    backfilled = load(backfill, "backfill", start, midpoint)
    repeat_backfill = load(backfill, "backfill", start, end)
    print("Replaying the full rebuild", file=sys.stderr)
    rebuilt = load(rebuild, "rebuild", start, end)
    fingerprints = [fingerprint(path) for path in (incremental, backfill, rebuild)]
    if not fingerprints[0] == fingerprints[1] == fingerprints[2]:
        raise RuntimeError("Incremental load, backfill, and rebuild produced different raw tables")
    expected_exclusions = sorted(api.excluded_job_details, key=lambda row: row[:3])
    if any(stored_job_exclusions(path) != expected_exclusions for path in (incremental, backfill, rebuild)):
        raise RuntimeError("Replayed job exclusions do not match the capture")
    run_count = len(api.runs)
    if (rebuilt != run_count or prefix + suffix != run_count
            or backfill_seed + backfilled != run_count or repeat_backfill != 0):
        raise RuntimeError("Replay run counts or backfill repeat do not reconcile")
    expected_counts = {"runs": run_count, "attempts": len(api.attempts), "jobs": api.loaded_jobs}
    if {table: result["rows"] for table, result in fingerprints[0].items()} != expected_counts:
        raise RuntimeError("Replayed raw tables do not match the capture counts")
    return {
        "snapshot_window": snapshot["window"], "split_at": midpoint.isoformat(),
        "incremental_bootstrap": prefix, "incremental_resume": suffix,
        "backfill_seed": backfill_seed, "backfill": backfilled, "repeated_backfill": repeat_backfill,
        "rebuild": rebuilt, "raw_tables": fingerprints[0],
        "coverage": observed,
        "captured_jobs": api.loaded_jobs + len(api.excluded_jobs),
        "jobs_excluded_by_raw_schema": api.excluded_jobs,
        "incremental_backfill_and_rebuild_match": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    with gzip.open(args.snapshot, "rt", encoding="utf-8") as source:
        snapshot = json.load(source)
    summary = json.dumps(replay(snapshot, args.output_dir), indent=2, sort_keys=True) + "\n"
    (args.output_dir / "reconciliation.json").write_text(summary, encoding="utf-8", newline="\n")
    print(summary, end="")


if __name__ == "__main__":
    main()
