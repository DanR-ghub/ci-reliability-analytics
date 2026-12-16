"""Read why each job that failed at random had failed: the first failure of every job that later passed in the same run.

It reads only the folders in data/raw that have no failure_causes.jsonl.gz yet, and writes one such file to each.
GitHub deletes a log 90 days after the job. A job without a row had no log left. The log itself is not saved, only its
cause, the number of the pull request, and the names of the failed tests.
"""

import argparse
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb

from capture_data import PatientActions, available, resume
from failure_causes import read_log
from raw_files import folders_without, window_rows, write_helper
from run_pilot import ROOT

KEPT = timedelta(days=90)
# The same jobs as in the reports: jobs under a minute are left out.
JOBS = """
    select c.repository, w.window_start, c.run_id, c.failed_job_id as job_id, r.created_at
    from analytics.rerun_random_failure_cases as c
    join analytics.rerun_run_outcomes as r using (repository, workflow_id, run_id)
    join intermediate.int_rerun_run_windows as w using (repository, workflow_id, run_id)
    where c.passed and c.median_seconds >= 60
    order by all
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, nargs="?", default=ROOT / "data/local/rerun-study.duckdb")
    args = parser.parse_args()
    folders = folders_without("failure_causes")
    if not folders:
        print("Every folder already has its failure causes")
        return
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        jobs = window_rows(db, JOBS, folders)
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))
    oldest = datetime.now(timezone.utc) - KEPT
    created = {(job["repository"], job["job_id"]): job.pop("created_at") for job in jobs}

    def read(repository, job_id):
        # A job can run some days after its run was created, so a log can outlive this date by a little.
        if created[repository, job_id] < oldest - timedelta(days=7):
            return None
        log = available(lambda: api.log(f"https://api.github.com/repos/{repository}/actions", job_id))
        return None if log is None else read_log(log)

    causes = resume(ROOT / "data/local/failure-causes.jsonl", list(created), read)
    found = [{**job, **causes[job["repository"], job["job_id"]]} for job in jobs
             if causes[job["repository"], job["job_id"]] is not None]
    write_helper(folders, "failure_causes", found)
    print(f"Wrote the causes of {len(found):,} of {len(jobs):,} random failures to {len(folders)} folders")


if __name__ == "__main__":
    main()
