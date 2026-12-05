"""Find failed runs in which no job ever started. GitHub reports them as failures, but nothing ran in them."""

import argparse
import base64
import csv
import json
import os
import struct
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RUNS = """
    select repository, run_id
    from rerun_input.attempts
    where run_attempt = 1 and conclusion = 'failure'
    order by all
"""
JOBS = """
    query($ids: [ID!]!) {
        nodes(ids: $ids) {
            ... on WorkflowRun { databaseId checkSuite { checkRuns(filterBy: {checkType: ALL}) { totalCount } } }
        }
    }
"""


def request(url, body=None):
    headers = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "ci-reliability-analytics"}
    for attempt in range(6):
        try:
            with urlopen(Request(url, json.dumps(body).encode() if body else None, headers), timeout=60) as response:
                result = json.load(response)
            if "errors" in result:
                raise RuntimeError(f"GitHub could not answer: {result['errors'][0]['message']}")
            return result
        except (HTTPError, URLError, TimeoutError) as error:
            reason = error
        time.sleep(5 * 2**attempt)
    raise RuntimeError(f"GitHub request failed: {reason}")


def node_id(repository_id, run_id):
    """Build the ID that GitHub's GraphQL API uses for a workflow run."""
    packed = b"\x93\x02\xce" + struct.pack(">I", repository_id) + b"\xcf" + struct.pack(">Q", run_id)
    return "WFR_" + base64.urlsafe_b64encode(packed).decode().rstrip("=")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, nargs="?", default=ROOT / "data/local/rerun-study.duckdb")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        runs = db.execute(RUNS).fetchall()

    unstarted = []
    for repository in sorted({repository for repository, _ in runs}):
        repository_id = request(f"https://api.github.com/repos/{repository}")["id"]
        ids = [run_id for name, run_id in runs if name == repository]

        def count_jobs(start):
            variables = {"ids": [node_id(repository_id, run_id) for run_id in ids[start:start + 50]]}
            return request("https://api.github.com/graphql", {"query": JOBS, "variables": variables})["data"]["nodes"]

        with ThreadPoolExecutor(max_workers=4) as pool:
            nodes = [node for batch in pool.map(count_jobs, range(0, len(ids), 50)) for node in batch]
        jobs = {node["databaseId"]: node["checkSuite"]["checkRuns"]["totalCount"] for node in nodes}
        found = [run_id for run_id in ids if jobs[run_id] == 0]
        print(f"{repository}: {len(found):,} of {len(ids):,} failed runs never started a job", flush=True)
        unstarted += [(repository, run_id) for run_id in found]

    with (ROOT / "data/raw/study/unstarted_runs.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["repository", "run_id"])
        writer.writerows(unstarted)


if __name__ == "__main__":
    main()
