"""Read which jobs failed in the first attempt of every failed run that was rerun, and of a sample of the others.

It reads only the folders in data/raw that have no failed_jobs.jsonl.gz yet, and writes one such file to each.
"""

import argparse
import os
from datetime import datetime
from pathlib import Path

import duckdb

from capture_data import PatientActions, read_jobs, resume
from raw_files import folders_without, window_rows, write_helper
from run_pilot import ROOT

RUNS = """
    select o.repository, w.window_start, o.run_id
    from analytics.rerun_run_outcomes as o
    join intermediate.int_rerun_run_windows as w using (repository, workflow_id, run_id)
    where o.rerun_initial_failure
    union all
    select repository, window_start, run_id
    from intermediate.int_rerun_unrepeated_failures
    where sampled
    order by all
"""


def seconds(job):
    if job["started_at"] is None or job["completed_at"] is None:
        return None
    started, completed = (datetime.fromisoformat(job[key]) for key in ("started_at", "completed_at"))
    return max(0, int((completed - started).total_seconds()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, nargs="?", default=ROOT / "data/local/rerun-study.duckdb")
    args = parser.parse_args()
    folders = folders_without("failed_jobs")
    if not folders:
        print("Every folder already has its failed jobs")
        return
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        runs = window_rows(db, RUNS, folders)
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))

    def read(repository, run_id):
        return read_jobs(api, f"https://api.github.com/repos/{repository}/actions", run_id, 1)

    keys = [(run["repository"], run["run_id"]) for run in runs]
    jobs = resume(ROOT / "data/local/first-attempt-jobs.jsonl", keys, read)
    missing = sum(jobs[key] is None for key in keys)
    print(f"GitHub no longer lists the jobs of {missing:,} of {len(keys):,} runs")
    failed = [{**run, "job_id": job["id"], "name": job["name"], "seconds": seconds(job)}
              for run, key in zip(runs, keys) for job in jobs[key] or () if job["conclusion"] == "failure"]
    write_helper(folders, "failed_jobs", failed)
    print(f"Wrote {len(failed):,} failed jobs to {len(folders)} folders")


if __name__ == "__main__":
    main()
