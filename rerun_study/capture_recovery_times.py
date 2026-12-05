"""Read when the failed and the first successful attempt ended for every run that a rerun turned green."""

import argparse
import csv
import os
from pathlib import Path

import duckdb

from capture_data import PatientActions, available, resume
from run_pilot import ROOT

PAIRS = """
    select o.repository, o.run_id, min(q.run_attempt) as green_attempt
    from analytics.rerun_run_outcomes as o
    join analytics.reruns_after_failure as q using (repository, workflow_id, run_id)
    where o.recovered and q.conclusion = 'success'
    group by all
    order by all
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, nargs="?", default=ROOT / "data/local/rerun-study.duckdb")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        pairs = db.execute(PAIRS).fetchall()
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))

    def read_end(repository, run_id, number):
        source = f"https://api.github.com/repos/{repository}/actions"
        attempt = available(lambda: api.attempt(source, run_id, number))
        return None if attempt is None else attempt["updated_at"]

    keys = [(repository, run_id, number) for repository, run_id, green in pairs for number in (1, green)]
    ends = resume(ROOT / "data/local/recovery-times.jsonl", keys, read_end)
    with (ROOT / "data/raw/study/recovery_times.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["repository", "run_id", "green_attempt", "failed_at", "green_at"])
        writer.writerows([*pair, ends[(*pair[:2], 1)], ends[pair]] for pair in pairs)


if __name__ == "__main__":
    main()
