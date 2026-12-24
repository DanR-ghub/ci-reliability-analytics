"""Count the reruns of another study again, only for the runs whose first attempt failed.

Huang and Lin, "On the Reruns of GitHub Actions Workflows" (https://doi.org/10.1145/3795771), report that 73.6% of the
job reruns succeeded. Their count covers every run with more than one attempt, also a run whose first attempt only
waited for approval. This script reads their file with the result of each attempt and keeps the runs whose first
attempt failed. It does not know whether a job started, so runs that never started can be among them, unlike in this
study. Their data is not in this repository. Download dataframe_job_rerun_distinct_with_conclusion.csv.gz
from the folder data/dataframes of https://github.com/jiangnanpro/Reruns-of-GHA-workflow (I used commit 080aa9e) and
give its path to the script.
"""

import argparse
import ast
import csv
import gzip
import json
from collections import Counter
from pathlib import Path

# One row has the lists of the reruns of one workflow on one branch.
LISTS = {"run": "reruns ids", "event": "event", "last": "last rerun's conclusion", "attempts": "rerun conclusion"}


def read_runs(path):
    """Return every rerun run with its project, event, last result, and the results of its attempts, if they are known."""
    csv.field_size_limit(10**9)
    runs = []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            values = zip(*(ast.literal_eval(row[column]) for column in LISTS.values()), strict=True)
            runs += [{"project": row["repo path"], **dict(zip(LISTS, value))} for value in values]
    return runs


def count_reruns(runs):
    """Return the published count and the counts of the runs whose first attempt failed. A run counts once."""
    known = [run for run in runs if run["attempts"]]
    failed = list({run["run"]: run for run in known if run["attempts"][0] == "failure"}.values())
    green = lambda some: [sum("success" in run["attempts"][1:] for run in some), len(some)]
    pull_requests = [run for run in failed if run["event"] == "pull_request"]
    by_number, by_project = [], []
    for number in (1, 2, 3):
        # The runs whose attempts before this rerun all failed.
        tried = [(run["project"], run["attempts"][number] == "success") for run in failed
                 if len(run["attempts"]) > number and set(run["attempts"][:number]) == {"failure"}]
        by_number.append([sum(success for _, success in tried), len(tried)])
        by_project.append((Counter(project for project, success in tried if success), Counter(project for project, _ in tried)))
    # The same shares if the first and second reruns came from the same projects, in the same proportions, as the third.
    thirds = by_project[-1][1]
    same_projects = [sum(count * green[project] / reruns[project] for project, count in thirds.items()) / max(thirds.total(), 1)
                     for green, reruns in by_project]
    return {
        "published": [sum(run["last"] == "success" for run in runs), len(runs)],
        "waited_for_approval": sum(run["attempts"][0] == "action_required" for run in known),
        "unknown_attempts": len(runs) - len(known),
        "failed_first": green(failed),
        "failed_first_projects": len({run["project"] for run in failed}),
        "pull_requests": green(pull_requests),
        "pull_request_projects": len({run["project"] for run in pull_requests}),
        "by_rerun_number": by_number,
        "shares_in_projects_with_thirds": [round(share, 3) for share in same_projects],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path, help="dataframe_job_rerun_distinct_with_conclusion.csv.gz")
    print(json.dumps(count_reruns(read_runs(parser.parse_args().path)), indent=2))
