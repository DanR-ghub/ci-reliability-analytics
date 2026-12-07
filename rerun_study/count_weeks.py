"""Count the pull request runs that GitHub still lists in each week, without reading any outcomes.

GitHub stops listing part of the older runs of some projects. The counts show from which week the listing is
complete, so the window of a project can be chosen before its outcomes are known.
"""

import argparse
import os
from datetime import timedelta
from urllib.parse import urlencode

from capture_data import WEEK, WORKFLOWS, PatientActions
from ingest_github import parse_utc

SECOND = timedelta(seconds=1)
PROJECTS = {**WORKFLOWS, "pytorch": ("pytorch/pytorch", 16521569)}


def listed_runs(api, repository, workflow, start, end):
    # GitHub's range is inclusive, so the week ends one second before the next Monday.
    created = f"{start:%Y-%m-%dT%H:%M:%SZ}..{end - SECOND:%Y-%m-%dT%H:%M:%SZ}"
    query = urlencode({"created": created, "event": "pull_request", "per_page": 1})
    payload, _ = api.get(f"https://api.github.com/repos/{repository}/actions/workflows/{workflow}/runs?{query}")
    return payload["total_count"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="*", help="Projects to count, all by default: " + ", ".join(PROJECTS))
    parser.add_argument("--start", default="2026-06-01T00:00:00Z", type=parse_utc, help="A Monday, in UTC")
    parser.add_argument("--end", default="2026-11-23T00:00:00Z", type=parse_utc, help="A Monday, in UTC")
    args = parser.parse_args()
    unknown = set(args.project) - PROJECTS.keys()
    if unknown:
        parser.error(f"unknown project: {', '.join(sorted(unknown))}")
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))
    print("project,week,listed_runs")
    for name in args.project or PROJECTS:
        repository, workflow = PROJECTS[name]
        week = args.start
        while week < args.end:
            print(f"{name},{week:%Y-%m-%d},{listed_runs(api, repository, workflow, week, week + WEEK)}", flush=True)
            week += WEEK


if __name__ == "__main__":
    main()
