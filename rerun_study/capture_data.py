"""Collect every finished week of pull request runs and their rerun history from the GitHub API.

Each project continues where its last folder in data/raw ends. A week is collected once it ended at least 7 days
ago: a rerun counts only if it starts within 7 days after the end of its window, so by then everything that counts
has happened and the week never changes. Each week gets its own folder, and earlier folders stay as they are.
"""

import argparse
import gzip
import json
import os
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from github_actions_api import GitHubActions
from ingest_github import parse_utc
from raw_files import RAW, batch_folders, utc, write_batch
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
}
# PyTorch is not collected every week. Its first folder holds a fixed random sample of 10,000 of the 31,902 runs from
# July 27 to September 21, 2026. For whole weeks after that, GitHub lists none of its runs, so weekly folders would
# have holes. An earlier window of PyTorch, collected with --since, gets a sample of the same share of its runs.
SAMPLED = {"pytorch": ("pytorch/pytorch", 16521569)}
SAMPLE_SHARES = {"pytorch": 10_000 / 31_902}
PROJECTS = {**WORKFLOWS, **SAMPLED}
WEEK = timedelta(days=7)
# Reruns that start more than 7 days after the end of the window do not count.
SETTLE = timedelta(days=7)
RUN_FIELDS = ("id", "workflow_id", "event", "status", "conclusion", "created_at", "run_attempt", "run_started_at")
ATTEMPT_FIELDS = ("id", "run_attempt", "status", "conclusion", "run_started_at")
JOB_FIELDS = ("id", "run_id", "name", "labels", "status", "conclusion", "started_at", "completed_at")
SERVER_WAIT = re.compile(r"server wait is (\d+) seconds")
TEMPORARY = re.compile(r"HTTP (429|5\d\d)|connection error")


class PatientActions(GitHubActions):
    """Wait out the hourly rate limit and temporary server errors."""

    def read(self, opener, request, parse):
        failures = 0
        while True:
            try:
                return super().read(opener, request, parse)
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


def windows(repository, root=RAW):
    """Return the start and the end of each window collected for a repository."""
    found = []
    for folder in batch_folders(root):
        with gzip.open(folder / "cohorts.jsonl.gz", "rt", encoding="utf-8") as file:
            cohort = json.loads(file.readline())
        if cohort["repository"].lower() == repository.lower():
            found.append((parse_utc(cohort["window_start"]), parse_utc(cohort["window_end"])))
    if not found:
        raise ValueError(f"No folder of {repository} in {root}. The first window is collected by hand.")
    return found


def last_end(repository, root=RAW):
    """Return the end of the newest window collected for a repository."""
    return max(end for _, end in windows(repository, root))


def first_start(repository, root=RAW):
    """Return the start of the oldest window collected for a repository."""
    return min(start for start, _ in windows(repository, root))


def finished_weeks(end, now):
    """Return each week after the end of the last window that ended at least 7 days before now."""
    weeks = []
    while end + WEEK + SETTLE <= now:
        weeks.append({"start": utc(end), "end": utc(end + WEEK), "attempt_start_cutoff": utc(end + WEEK + SETTLE)})
        end += WEEK
    return weeks


def earlier_window(start, since):
    """Return one window from since to the start of the oldest folder, or nothing if it already starts by then."""
    if since >= start:
        return []
    return [{"start": utc(since), "end": utc(start), "attempt_start_cutoff": utc(start + SETTLE)}]


def draw_sample(run_ids, share, seed):
    """Return a fixed random share of the runs. The same runs and seed give the same sample."""
    ordered = sorted(run_ids)
    if share is None:
        return ordered
    return sorted(random.Random(seed).sample(ordered, round(len(ordered) * share)))


def list_runs(api, source, workflow, window, path, share=None, seed=None):
    if not path.exists():
        started = datetime.now(timezone.utc)
        runs = api.runs(source, workflow, parse_utc(window["start"]), parse_utc(window["end"]), event="pull_request")
        runs = {run["id"]: describe(run, RUN_FIELDS) for run in runs}
        if not runs:
            # Every project in the study has runs every week. An empty week means GitHub did not list them.
            raise RuntimeError(f"GitHub listed no runs of workflow {workflow} from {window['start']} to "
                               f"{window['end']}. Nothing was saved.")
        finished = datetime.now(timezone.utc)
        path.write_text(json.dumps({"started_at": f"{started:%Y-%m-%dT%H:%M:%SZ}",
                                    "finished_at": f"{finished:%Y-%m-%dT%H:%M:%SZ}",
                                    "listed_runs": len(runs),
                                    "runs": [runs[key] for key in draw_sample(runs, share, seed)]}),
                        encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def capture_week(api, name, window, work, root=RAW):
    """Collect the runs, attempts, and rerun jobs of one week and save them as one folder."""
    repository, workflow = PROJECTS[name]
    source = f"https://api.github.com/repos/{repository}/actions"
    prefix = work / f"{name}-{window['start'][:10]}"
    listing = list_runs(api, source, workflow, window, Path(f"{prefix}-runs.json"), SAMPLE_SHARES.get(name), prefix.name)
    runs = {run["id"]: run for run in listing["runs"]}
    reruns = resume(Path(f"{prefix}-attempts.jsonl"), [(key,) for key, run in runs.items() if run["run_attempt"] > 1],
                    lambda run_id: read_attempts(api, source, runs[run_id]))
    attempts = {key: reruns.get((key,)) or read_attempts(api, source, run) for key, run in runs.items()}
    cutoff = parse_utc(window["attempt_start_cutoff"])
    keys = [(run_id, number) for run_id, rows in attempts.items()
            for number in rerun_attempts_after_failure(rows, cutoff)]
    jobs = resume(Path(f"{prefix}-jobs.jsonl"), keys, lambda run_id, number: read_jobs(api, source, run_id, number))
    histories = [{"run": {"id": run_id, "workflow_id": workflow},
                  "attempts": [{"attempt": row, "jobs": jobs.get((run_id, row["run_attempt"]))} for row in rows]}
                 for run_id, rows in attempts.items()]
    snapshot = {"schema_version": 1, "repository": repository, "workflow_id": workflow, "window": window,
                "enumerations": {"after": listing}, "histories": histories}
    folder = write_batch(snapshot, root)
    size = sum(path.stat().st_size for path in folder.iterdir())
    print(f"{name}: saved {folder.relative_to(root).as_posix()} ({size / 1e6:.1f} MB)", flush=True)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workflow", nargs="*", help="Projects to collect, all by default: " + ", ".join(WORKFLOWS)
                        + ". With --since also " + ", ".join(SAMPLED))
    parser.add_argument("--root", type=Path, default=RAW, help="Folder of the raw files. Default: data/raw")
    parser.add_argument("--now", type=parse_utc, default=datetime.now(timezone.utc),
                        help="Collect the weeks finished by this time instead of now, for a test")
    parser.add_argument("--since", type=parse_utc,
                        help="Instead of the new weeks, collect one window from this Monday to the start of the oldest "
                             "folder of each project")
    args = parser.parse_args()
    unknown = set(args.workflow) - (PROJECTS if args.since else WORKFLOWS).keys()
    if unknown:
        parser.error(f"unknown project: {', '.join(sorted(unknown))}")
    api = PatientActions(os.environ.get("GITHUB_TOKEN"))
    work = ROOT / "data/local/rerun-study"
    work.mkdir(parents=True, exist_ok=True)
    if args.since:
        plan = {name: earlier_window(first_start(PROJECTS[name][0], args.root), args.since)
                for name in args.workflow or WORKFLOWS}
    else:
        plan = {name: finished_weeks(last_end(WORKFLOWS[name][0], args.root), args.now)
                for name in args.workflow or WORKFLOWS}
    if not any(plan.values()):
        print("Every finished week is already collected")
    for name, weeks in plan.items():
        for window in weeks:
            capture_week(api, name, window, work, args.root)


if __name__ == "__main__":
    main()
