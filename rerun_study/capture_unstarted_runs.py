"""Find failed runs in which no job ever started. GitHub reports them as failures, but nothing ran in them.

It reads only the folders in data/raw that have no unstarted_runs.jsonl.gz yet, and writes one such file to each.
Collect it first: the other helper files depend on which runs failed. A run that GitHub has deleted since it was
listed stays a failed run, because nobody can tell any more whether a job started.
"""

import argparse
import base64
import json
import os
import struct
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from raw_files import ROOT, folders_without, window_rows, write_helper  # noqa: E402

RUNS = """
    select a.repository, w.window_start, a.run_id
    from rerun_input.attempts as a
    join intermediate.int_rerun_run_windows as w using (repository, workflow_id, run_id)
    where a.run_attempt = 1 and a.conclusion = 'failure'
    order by all
"""
JOBS = """
    query($ids: [ID!]!) {
        nodes(ids: $ids) {
            ... on WorkflowRun { databaseId checkSuite { checkRuns(filterBy: {checkType: ALL}) { totalCount } } }
        }
    }
"""


def temporary(error):
    """Whether the same request can work later: a rate limit, a server error, or a lost connection."""
    return not isinstance(error, HTTPError) or error.code in (403, 429) or error.code >= 500


def request(url, body=None):
    headers = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "ci-reliability-analytics"}
    for attempt in range(6):
        try:
            with urlopen(Request(url, json.dumps(body).encode() if body else None, headers), timeout=60) as response:
                result = json.load(response)
            # GitHub names each deleted run in an error and still answers for the others.
            errors = [item for item in result.get("errors", ()) if item.get("type") != "NOT_FOUND"]
            if errors:
                raise RuntimeError(f"GitHub could not answer: {errors[0]['message']}")
            return result
        except (HTTPError, URLError, TimeoutError) as error:
            reason = error
            if not temporary(error):
                break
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
    folders = folders_without("unstarted_runs")
    if not folders:
        print("Every folder already has its unstarted runs")
        return
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        runs = window_rows(db, RUNS, folders)

    unstarted = []
    for repository in sorted({run["repository"] for run in runs}):
        repository_id = request(f"https://api.github.com/repos/{repository}")["id"]
        ids = [run["run_id"] for run in runs if run["repository"] == repository]

        def count_jobs(start):
            variables = {"ids": [node_id(repository_id, run_id) for run_id in ids[start:start + 50]]}
            return request("https://api.github.com/graphql", {"query": JOBS, "variables": variables})["data"]["nodes"]

        with ThreadPoolExecutor(max_workers=4) as pool:
            nodes = [node for batch in pool.map(count_jobs, range(0, len(ids), 50)) for node in batch]
        jobs = {node["databaseId"]: node["checkSuite"]["checkRuns"]["totalCount"] for node in nodes if node}
        # Single runs can be deleted. If most are missing, GitHub did not answer for the project.
        if len(jobs) < len(ids) / 2:
            raise RuntimeError(f"{repository}: GitHub has only {len(jobs):,} of {len(ids):,} failed runs. "
                               "Nothing was saved.")
        found = {run_id for run_id in ids if jobs.get(run_id) == 0}
        print(f"{repository}: {len(found):,} of {len(ids):,} failed runs never started a job", flush=True)
        if len(jobs) < len(ids):
            print(f"{repository}: GitHub no longer has {len(ids) - len(jobs):,} of these runs", flush=True)
        unstarted += [run for run in runs if run["repository"] == repository and run["run_id"] in found]
    write_helper(folders, "unstarted_runs", unstarted)


if __name__ == "__main__":
    main()
