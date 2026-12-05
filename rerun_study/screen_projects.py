"""Count failed pull request runs that were rerun, without reading the rerun outcomes."""

import argparse
import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from capture_data import PatientActions, available
from ingest_github import parse_utc


def screen(api, repository, workflow, start, end):
    source = f"https://api.github.com/repos/{repository}/actions"
    runs = list(api.runs(source, workflow, start, end, event="pull_request"))
    reruns = [run for run in runs if run["run_attempt"] > 1]

    def failed_first(run):
        first = available(lambda: api.attempt(source, run["id"], 1))
        return first is not None and first["conclusion"] == "failure"

    with ThreadPoolExecutor(max_workers=4) as pool:
        failed = [run for run, first_failed in zip(reruns, pool.map(failed_first, reruns)) if first_failed]
    return [Counter(run["path"].rpartition("/")[2] for run in group) for group in (runs, reruns, failed)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="+", help="owner/repository, or owner/repository:workflow.yml")
    parser.add_argument("--start", default="2026-09-28T00:00:00Z", type=parse_utc)
    parser.add_argument("--end", default="2026-11-23T00:00:00Z", type=parse_utc)
    args = parser.parse_args()
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))
    print("repository,workflow,runs,rerun_runs,failed_runs_rerun")
    for target in args.target:
        repository, _, workflow = target.partition(":")
        runs, reruns, failed = screen(api, repository, workflow or None, args.start, args.end)
        for name in sorted(runs, key=lambda name: -failed[name])[:3]:
            print(f"{repository},{name},{runs[name]},{reruns[name]},{failed[name]}", flush=True)


if __name__ == "__main__":
    main()
