"""Read which jobs failed in the first attempt of every failed run that was rerun, and of a sample of the others."""

import argparse
import csv
import os
from datetime import datetime
from pathlib import Path

import duckdb

from capture_data import PatientActions, read_jobs, resume
from run_pilot import ROOT

RUNS = """
    select repository, run_id
    from analytics.rerun_run_outcomes
    where rerun_initial_failure
    union all
    select repository, run_id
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
    with duckdb.connect(str(args.database), read_only=True) as db:
        runs = db.execute(RUNS).fetchall()
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))

    def read(repository, run_id):
        return read_jobs(api, f"https://api.github.com/repos/{repository}/actions", run_id, 1)

    jobs = resume(ROOT / "data/local/first-attempt-jobs.jsonl", runs, read)
    missing = sum(jobs[run] is None for run in runs)
    print(f"GitHub no longer lists the jobs of {missing:,} of {len(runs):,} runs")
    with (ROOT / "data/raw/study/failed_jobs.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["repository", "run_id", "job_id", "name", "seconds"])
        writer.writerows([*run, job["id"], job["name"], seconds(job)] for run in runs for job in jobs[run] or ()
                         if job["conclusion"] == "failure")


if __name__ == "__main__":
    main()
