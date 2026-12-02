"""Build the run-level dbt metrics from normalized Actions cohort snapshots."""

import argparse
import gzip
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from ingest_github import parse_utc
from run_pilot import ROOT, build_dbt


INPUT_SCHEMA = """
create schema rerun_input;
create table rerun_input.cohorts (
    repository varchar,
    workflow_id bigint,
    window_start timestamptz not null,
    window_end timestamptz not null,
    attempt_start_cutoff timestamptz not null,
    primary key (repository, workflow_id),
    check (window_start < window_end)
);
create table rerun_input.runs (
    repository varchar,
    workflow_id bigint,
    run_id bigint,
    created_at timestamptz not null,
    status varchar,
    conclusion varchar,
    latest_attempt integer,
    primary key (repository, workflow_id, run_id)
);
create table rerun_input.attempts (
    repository varchar not null,
    workflow_id bigint not null,
    run_id bigint not null,
    run_attempt integer not null,
    run_started_at timestamptz,
    status varchar,
    conclusion varchar
);
"""


def load_snapshot(db, path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        snapshot = json.load(file)
    if snapshot["schema_version"] != 1:
        raise ValueError(f"Unsupported cohort snapshot version in {path.name}")
    workflow = (snapshot["repository"].lower(), snapshot["workflow_id"])
    window = snapshot["window"]
    bounds = tuple(parse_utc(window[field]) for field in ("start", "end", "attempt_start_cutoff"))
    db.execute("insert into rerun_input.cohorts values (?, ?, ?, ?, ?)", (*workflow, *bounds))
    run_rows = []
    for run in snapshot["enumerations"]["after"]["runs"]:
        if run["workflow_id"] != workflow[1]:
            raise ValueError(f"Run {run['id']} belongs to a different workflow")
        run_rows.append((run["id"], parse_utc(run["created_at"]), run["status"],
                         run["conclusion"], run["run_attempt"]))
    if run_rows:
        db.execute("""
            insert into rerun_input.runs
            select ?, ?, unnest(?), unnest(?), unnest(?), unnest(?), unnest(?)
        """, [*workflow, *zip(*run_rows)])

    attempt_rows = []
    history_ids = set()
    for history in snapshot["histories"]:
        run = history["run"]
        run_id = run["id"]
        if run["workflow_id"] != workflow[1] or run_id in history_ids:
            raise ValueError(f"Unexpected or repeated history for run {run_id}")
        history_ids.add(run_id)
        for item in history["attempts"]:
            attempt = item["attempt"]
            if attempt["id"] != run_id:
                raise ValueError(f"Attempt belongs to a different run than {run_id}")
            started_at = attempt["run_started_at"]
            attempt_rows.append((run_id, attempt["run_attempt"],
                                 parse_utc(started_at) if started_at is not None else None,
                                 attempt["status"], attempt["conclusion"]))
    if attempt_rows:
        db.execute("""
            insert into rerun_input.attempts
            select ?, ?, unnest(?), unnest(?), unnest(?), unnest(?), unnest(?)
        """, [*workflow, *zip(*attempt_rows)])


def build_kpis(snapshots, output):
    if output.suffix.lower() != ".duckdb" or output == ROOT / "data/local/pilot.duckdb":
        raise ValueError("Choose a separate .duckdb output for rerun analysis")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="rerun-kpis-", dir=output.parent) as directory:
        scratch = Path(directory)
        database = scratch / output.name
        with duckdb.connect(str(database)) as db:
            db.execute("set timezone = 'UTC'")
            db.execute(INPUT_SCHEMA)
            db.begin()
            for path in snapshots:
                load_snapshot(db, path)
            db.commit()
        build_dbt(database, scratch, selection="tag:rerun_kpis", variables={"rerun_kpis": True})
        os.replace(database, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="+", type=Path, help="One normalized .json.gz snapshot per workflow")
    parser.add_argument("--output", type=Path, default=ROOT / "data/local/rerun-kpis.duckdb")
    args = parser.parse_args()
    output = args.output.resolve()
    build_kpis(args.snapshot, output)
    print(f"Verified metrics and run outcomes in {output}")


if __name__ == "__main__":
    main()
