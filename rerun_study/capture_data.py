"""Collect pull request runs and their rerun history for the rerun study from the GitHub API."""

import argparse
import gzip
import json
import os
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from github_actions_api import GitHubActions
from ingest_github import parse_utc
from run_pilot import ROOT


WORKFLOWS = {
    "next.js": ("vercel/next.js", 57419851),
    "vscode": ("microsoft/vscode", 4196599),
    "trino": ("trinodb/trino", 1077735),
    "netty": ("netty/netty", 4451519),
    "moby": ("moby/moby", 26704268),
    "containerd": ("containerd/containerd", 962330),
    "airflow": ("apache/airflow", 160036866),
    "cpython": ("python/cpython", 6676),
    "angular": ("angular/angular", 98951684),
    "pytorch": ("pytorch/pytorch", 16521569),
}
# PyTorch reruns too many runs to read them all. Fixed random samples stand in for the full list.
RUN_SAMPLES = {"pytorch": 10_000}
JOB_SAMPLES = {"pytorch": 1_000}
WINDOW = {
    "start": "2026-09-28T00:00:00Z",
    "end": "2026-11-23T00:00:00Z",
    "attempt_start_cutoff": "2026-11-30T00:00:00Z",
}
# Angular and Netty rerun few runs, so I read every full week GitHub still lists.
LONG_WINDOW = {**WINDOW, "start": "2026-02-09T00:00:00Z"}
# GitHub no longer lists most PyTorch runs from October and November.
WINDOWS = {"angular": LONG_WINDOW, "netty": LONG_WINDOW, "pytorch": {
    "start": "2026-07-27T00:00:00Z",
    "end": "2026-09-21T00:00:00Z",
    "attempt_start_cutoff": "2026-09-28T00:00:00Z",
}}
RUN_FIELDS = ("id", "workflow_id", "event", "status", "conclusion", "created_at", "run_attempt", "run_started_at")
ATTEMPT_FIELDS = ("id", "run_attempt", "status", "conclusion", "run_started_at")
JOB_FIELDS = ("id", "run_id", "name", "labels", "status", "conclusion", "started_at", "completed_at")
SERVER_WAIT = re.compile(r"server wait is (\d+) seconds")
TEMPORARY = re.compile(r"HTTP (429|5\d\d)|connection error")


class PatientActions(GitHubActions):
    """Wait out the hourly rate limit and temporary server errors."""

    def get(self, url):
        failures = 0
        while True:
            try:
                return super().get(url)
            except RuntimeError as error:
                wait = SERVER_WAIT.search(str(error))
                if wait is not None:
                    delay = int(wait[1]) + 5
                    print(f"Rate limit reached, waiting {delay} seconds", flush=True)
                elif TEMPORARY.search(str(error)) and failures < 10:
                    failures += 1
                    delay = 30
                else:
                    raise
            self.sleep(delay)

    def jobs(self, source_url, run_id, number):
        # GitHub times out on long job listings with 100 rows per page.
        return self.collect(f"{source_url}/runs/{run_id}/attempts/{number}/jobs?per_page=25", "jobs")


def select(record, fields):
    return {field: record[field] for field in fields}


def describe(record, fields):
    actor = record.get("triggering_actor")
    by_bot = actor["type"] == "Bot" if actor else record.get("by_bot")
    return {**select(record, fields), "by_bot": by_bot}


def available(read):
    """Return None for records GitHub no longer serves, so they stay visible as gaps."""
    try:
        return read()
    except RuntimeError as error:
        if "HTTP 404" in str(error) or "HTTP 410" in str(error):
            return None
        raise


def read_attempts(api, source, run):
    # The run listing already describes the latest attempt.
    earlier = [available(lambda: api.attempt(source, run["id"], number)) for number in range(1, run["run_attempt"])]
    return [describe(attempt, ATTEMPT_FIELDS) for attempt in (*earlier, run) if attempt is not None]


def rerun_attempts_after_failure(attempts, cutoff):
    first = attempts[0]
    if first["run_attempt"] != 1 or first["conclusion"] != "failure":
        return []
    return [attempt["run_attempt"] for attempt in attempts[1:]
            if attempt["run_started_at"] is not None and parse_utc(attempt["run_started_at"]) < cutoff]


def read_jobs(api, source, run_id, number):
    jobs = available(lambda: api.jobs(source, run_id, number))
    return None if jobs is None else sorted((select(job, JOB_FIELDS) for job in jobs), key=lambda job: job["id"])


def resume(path, keys, read):
    """Read each key once. An interrupted capture continues from the saved lines."""
    saved = {}
    if path.exists():
        with path.open(encoding="utf-8") as file:
            saved = {tuple(key): value for key, value in map(json.loads, file)}
    pending = [key for key in keys if key not in saved]
    print(f"{path.stem}: {len(pending):,} of {len(keys):,} left to read", flush=True)
    lock = Lock()
    with path.open("a", encoding="utf-8") as file, ThreadPoolExecutor(max_workers=4) as pool:
        def store(key):
            value = read(*key)
            with lock:
                file.write(json.dumps([key, value]) + "\n")
                file.flush()
                saved[key] = value

        try:
            for _ in pool.map(store, pending):
                pass
        except BaseException:
            pool.shutdown(cancel_futures=True)
            raise
    return saved


def draw_sample(name, run_ids, size):
    ordered = sorted(run_ids)
    if size is None or size >= len(ordered):
        return set(ordered)
    return set(random.Random(name).sample(ordered, size))


def list_runs(api, source, workflow, name, path):
    if not path.exists():
        started = datetime.now(timezone.utc)
        window = WINDOWS.get(name, WINDOW)
        runs = api.runs(source, workflow, parse_utc(window["start"]), parse_utc(window["end"]), event="pull_request")
        runs = {run["id"]: describe(run, RUN_FIELDS) for run in runs}
        sample = draw_sample(name, runs, RUN_SAMPLES.get(name))
        finished = datetime.now(timezone.utc)
        path.write_text(json.dumps({"started_at": f"{started:%Y-%m-%dT%H:%M:%SZ}",
                                    "finished_at": f"{finished:%Y-%m-%dT%H:%M:%SZ}",
                                    "listed_runs": len(runs), "runs": [runs[key] for key in sorted(sample)]}),
                        encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def capture_attempts(api, name, work):
    repository, workflow = WORKFLOWS[name]
    source = f"https://api.github.com/repos/{repository}/actions"
    listing = list_runs(api, source, workflow, name, work / f"{name}-runs.json")
    runs = {run["id"]: run for run in listing["runs"]}
    reruns = resume(work / f"{name}-attempts.jsonl", [(key,) for key, run in runs.items() if run["run_attempt"] > 1],
                    lambda run_id: read_attempts(api, source, runs[run_id]))
    return listing, {key: reruns.get((key,)) or read_attempts(api, source, run) for key, run in runs.items()}


def capture_jobs(api, name, work, listing, attempts):
    repository, workflow = WORKFLOWS[name]
    source = f"https://api.github.com/repos/{repository}/actions"
    window = WINDOWS.get(name, WINDOW)
    cutoff = parse_utc(window["attempt_start_cutoff"])
    sample = draw_sample(f"{name}-jobs", attempts, JOB_SAMPLES.get(name))
    keys = [(run_id, number) for run_id, rows in attempts.items() if run_id in sample
            for number in rerun_attempts_after_failure(rows, cutoff)]
    jobs = resume(work / f"{name}-jobs.jsonl", keys, lambda run_id, number: read_jobs(api, source, run_id, number))
    histories = [{"run": {"id": run_id, "workflow_id": workflow},
                  "attempts": [{"attempt": row, "jobs": jobs.get((run_id, row["run_attempt"]))} for row in rows]}
                 for run_id, rows in attempts.items()]
    snapshot = {"schema_version": 1, "repository": repository, "workflow_id": workflow, "window": window,
                "enumerations": {"after": listing}, "histories": histories}
    destination = ROOT / f"data/cohorts/{name}-pull-requests-{window['start'][:10]}--{window['end'][:10]}.json.gz"
    content = json.dumps(snapshot, sort_keys=True, separators=(",", ":")).encode("utf-8")
    destination.write_bytes(gzip.compress(content, compresslevel=9, mtime=0))
    print(f"{name}: saved {destination.name} ({destination.stat().st_size / 1e6:.1f} MB)", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workflow", nargs="*", help="Workflows to collect, all by default: " + ", ".join(WORKFLOWS))
    args = parser.parse_args()
    unknown = set(args.workflow) - WORKFLOWS.keys()
    if unknown:
        parser.error(f"unknown workflow: {', '.join(sorted(unknown))}")
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))
    work = ROOT / "data/local/rerun-study"
    work.mkdir(parents=True, exist_ok=True)
    names = args.workflow or list(WORKFLOWS)
    histories = {name: capture_attempts(api, name, work) for name in names}
    for name in names:
        capture_jobs(api, name, work, *histories[name])


if __name__ == "__main__":
    main()
