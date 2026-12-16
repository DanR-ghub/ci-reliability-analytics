"""Record where each raw data file came from, when it was collected, and its SHA-256 digest.

Run it after collecting data. The rerun pipeline refuses a raw file whose digest does not match.
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/manifest.csv"
FIELDS = ("path", "source", "collected_at", "sha256")
SNAPSHOT_SOURCE = "GitHub REST API: workflow runs, their attempts, and jobs. Snapshot of the first study"
RAW_SOURCES = {
    "cohorts": "rerun_study/capture_data.py: window of the collection and when it ran",
    "runs": "GitHub REST API: /actions/workflows/{id}/runs",
    "attempts": "GitHub REST API: /actions/runs/{id}/attempts/{n}",
    "jobs": "GitHub REST API: /actions/runs/{id}/attempts/{n}/jobs",
}
HELPER_SOURCES = {
    "unstarted_runs": "GitHub GraphQL API: check runs of each failed run",
    "recovery_times": "GitHub REST API: /actions/runs/{id}/attempts/{n}, when each attempt ended",
    "failed_jobs": "GitHub REST API: /actions/runs/{id}/attempts/1/jobs of failed runs",
    "failure_causes": "GitHub REST API: /actions/jobs/{id}/logs of jobs that failed at random, read by "
                      "rerun_study/failure_causes.py",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_manifest(path=MANIFEST):
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8", newline="") as file:
        return {row["path"]: row for row in csv.DictReader(file)}


def verify(path, manifest):
    """Return the manifest row of a raw file of this repository, or None for a file elsewhere, such as a test file."""
    path = path.resolve()
    if not path.is_relative_to(ROOT):
        return None
    name = path.relative_to(ROOT).as_posix()
    if name not in manifest:
        raise ValueError(f"{name} is not in {MANIFEST.relative_to(ROOT).as_posix()}. Run scripts/write_manifest.py")
    if digest(path) != manifest[name]["sha256"]:
        raise ValueError(f"{name} changed since it was recorded. Run scripts/write_manifest.py after collecting data")
    return manifest[name]


def snapshot_finished_at(path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        return json.load(file)["enumerations"]["after"]["finished_at"]


def batch_finished_at(folder):
    with gzip.open(folder / "cohorts.jsonl.gz", "rt", encoding="utf-8") as file:
        return json.loads(file.readline())["collection_finished_at"]


def build(previous, now):
    rows = []
    for folder in sorted(path.parent for path in (ROOT / "data/raw").glob("*/*/cohorts.jsonl.gz")):
        collected_at = batch_finished_at(folder)
        for table, source in RAW_SOURCES.items():
            path = folder / f"{table}.jsonl.gz"
            rows.append({"path": path.relative_to(ROOT).as_posix(), "source": source,
                         "collected_at": collected_at, "sha256": digest(path)})
        for table, source in HELPER_SOURCES.items():
            path = folder / f"{table}.jsonl.gz"
            if not path.exists():
                continue
            name, sha = path.relative_to(ROOT).as_posix(), digest(path)
            # These files do not record when they were collected, so a new or changed file gets the time of this run.
            old = previous.get(name)
            helper_at = old["collected_at"] if old and old["sha256"] == sha else f"{now:%Y-%m-%dT%H:%M:%SZ}"
            rows.append({"path": name, "source": source, "collected_at": helper_at, "sha256": sha})
    for path in sorted((ROOT / "data/cohorts").glob("*.json.gz")):
        rows.append({"path": path.relative_to(ROOT).as_posix(), "source": SNAPSHOT_SOURCE,
                     "collected_at": snapshot_finished_at(path), "sha256": digest(path)})
    return rows


def render(rows):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the manifest is out of date, without writing it")
    args = parser.parse_args()
    content = render(build(read_manifest(), datetime.now(timezone.utc)))
    current = MANIFEST.read_text(encoding="utf-8") if MANIFEST.is_file() else ""
    if args.check:
        if content != current:
            sys.exit(f"{MANIFEST.relative_to(ROOT).as_posix()} is out of date. Run scripts/write_manifest.py")
        return
    MANIFEST.write_bytes(content.encode("utf-8"))
    print(f"Recorded {content.count(chr(10)) - 1} files in {MANIFEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
