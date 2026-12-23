"""Read when the failed and the first successful attempt ended for every run that a rerun turned green.

It reads only the folders in data/raw that have no recovery_times.jsonl.gz yet, and writes one such file to each.
A run that GitHub has deleted since it was listed gets no row, so its time to green stays unknown.
"""

import argparse
import os
from pathlib import Path

import duckdb

from capture_data import PatientActions, available, resume
from raw_files import folders_without, utc, window_rows, write_helper
from run_pilot import ROOT

PAIRS = """
    select o.repository, w.window_start, o.run_id, min(q.run_attempt) as green_attempt
    from analytics.rerun_run_outcomes as o
    join intermediate.int_rerun_run_windows as w using (repository, workflow_id, run_id)
    join analytics.reruns_after_failure as q using (repository, workflow_id, run_id)
    where o.recovered and q.conclusion = 'success'
    group by all
    order by all
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, nargs="?", default=ROOT / "data/local/rerun-study.duckdb")
    args = parser.parse_args()
    folders = folders_without("recovery_times")
    if not folders:
        print("Every folder already has its recovery times")
        return
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        pairs = window_rows(db, PAIRS, folders)
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))

    def read_end(repository, run_id, number):
        source = f"https://api.github.com/repos/{repository}/actions"
        attempt = available(lambda: api.attempt(source, run_id, number))
        return None if attempt is None else attempt["updated_at"]

    keys = [(pair["repository"], pair["run_id"], number) for pair in pairs for number in (1, pair["green_attempt"])]
    ends = resume(ROOT / "data/local/recovery-times.jsonl", keys, read_end)
    known = []
    for pair in pairs:
        key = (pair["repository"], pair["run_id"])
        failed, green = ends[(*key, 1)], ends[(*key, pair["green_attempt"])]
        if failed is not None and green is not None:
            known.append({**pair, "failed_at": utc(failed), "green_at": utc(green)})
    if len(known) < len(pairs) / 2:
        raise RuntimeError(f"GitHub has only {len(known):,} of {len(pairs):,} runs that turned green. "
                           "Nothing was saved.")
    write_helper(folders, "recovery_times", known)
    print(f"Wrote the recovery times of {len(known):,} runs to {len(folders)} folders")
    if len(known) < len(pairs):
        print(f"GitHub no longer has {len(pairs) - len(known):,} other runs that turned green")


if __name__ == "__main__":
    main()
