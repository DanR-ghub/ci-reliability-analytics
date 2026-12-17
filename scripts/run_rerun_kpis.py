"""Build the dbt models of the rerun study from the raw files in data/raw."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

from ingest_github import parse_utc
from raw_files import FILES, HELPERS, batch_folders, load_table, missing_files, read_snapshot, write_batch
from run_pilot import ROOT, build_dbt
from write_manifest import read_manifest, verify


INPUT_SCHEMA = """
create schema rerun_input;
create table rerun_input.cohorts (
    repository varchar,
    workflow_id bigint,
    window_start timestamptz not null,
    window_end timestamptz not null,
    attempt_start_cutoff timestamptz not null,
    -- Runs GitHub listed in the window. A folder that holds a sample has fewer runs than this.
    listed_runs bigint,
    primary key (repository, workflow_id, window_start),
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
    conclusion varchar,
    has_job_listing boolean not null,
    by_bot boolean
);
create table rerun_input.jobs (
    repository varchar,
    workflow_id bigint,
    run_id bigint,
    run_attempt integer,
    job_id bigint,
    name varchar,
    labels varchar[],
    status varchar,
    conclusion varchar,
    started_at timestamptz,
    completed_at timestamptz,
    primary key (repository, workflow_id, run_id, run_attempt, job_id)
);
create table rerun_input.recovery_times (
    repository varchar,
    run_id bigint,
    green_attempt integer,
    failed_at timestamptz,
    green_at timestamptz,
    primary key (repository, run_id)
);
create table rerun_input.failed_jobs (
    repository varchar,
    run_id bigint,
    job_id bigint,
    name varchar,
    seconds bigint,
    primary key (repository, job_id)
);
create table rerun_input.failure_causes (
    repository varchar,
    run_id bigint,
    job_id bigint,
    cause varchar not null,
    pull_request bigint,
    failed_tests integer not null,
    tests varchar[] not null,
    primary key (repository, job_id)
);
create table rerun_input.raw_files (
    path varchar primary key,
    source varchar not null,
    collected_at timestamptz not null,
    sha256 varchar not null
);
create table rerun_input.unstarted_runs (
    repository varchar,
    run_id bigint,
    primary key (repository, run_id)
);
"""


def record_raw_file(db, row):
    if row is not None:
        db.execute("insert into rerun_input.raw_files values (?, ?, ?, ?)",
                   [row["path"], row["source"], parse_utc(row["collected_at"]), row["sha256"]])


def collect_inputs(db, inputs, scratch, manifest, allow_incomplete=False):
    """Check each input against the manifest and return the files of each table.

    An input is a folder of raw files or an older .json.gz snapshot, which is split into raw files first. A snapshot
    has no helper files. A folder must have all of them, except while rerun_study collects them.
    """
    files = {table: [] for table in FILES}
    for number, path in enumerate(inputs):
        if path.is_file():
            record_raw_file(db, verify(path, manifest))
            path = write_batch(read_snapshot(path), scratch / f"input-{number}")
        else:
            missing = missing_files(path)
            if missing and not (allow_incomplete and set(missing) <= HELPERS.keys()):
                raise ValueError(f"{path} has no {', '.join(missing)}. Run the collection in rerun_study first.")
        for table in FILES:
            file = path / f"{table}.jsonl.gz"
            if file.exists():
                record_raw_file(db, verify(file, manifest))
                files[table].append(file)
    return files


def build_kpis(inputs, output, allow_incomplete=False):
    if output.suffix.lower() != ".duckdb" or output == ROOT / "data/local/pilot.duckdb":
        raise ValueError("Choose a separate .duckdb output for rerun analysis")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="rerun-kpis-", dir=output.parent) as directory:
        scratch = Path(directory)
        database = scratch / output.name
        with duckdb.connect(str(database)) as db:
            db.execute("set timezone = 'UTC'")
            db.execute(INPUT_SCHEMA)
            manifest = read_manifest()
            db.begin()
            files = collect_inputs(db, inputs, scratch, manifest, allow_incomplete)
            for table in FILES:
                if not files[table]:
                    continue
                # Only the jobs of reruns are used. Older snapshots also hold the jobs of first attempts.
                where = "run_attempt > 1" if table == "jobs" else "true"
                load_table(db, table, files[table], f"rerun_input.{table}", where)
            db.commit()
            recorded = db.execute("select count(*) from rerun_input.raw_files").fetchone()[0]
        variables = {"rerun_kpis": True}
        build_dbt(database, scratch, selection="tag:rerun_kpis", variables=variables)
        if recorded:
            build_dbt(database, scratch, selection="source:rerun_input.raw_files", variables=variables,
                      command=("source", "freshness"))
        os.replace(database, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="*", type=Path,
                        help="Folders of raw files or older .json.gz snapshots. Default: every folder in data/raw.")
    parser.add_argument("--output", type=Path, default=ROOT / "data/local/rerun-kpis.duckdb")
    parser.add_argument("--allow-incomplete", action="store_true",
                        help="Build from folders that still need helper files, while rerun_study collects them")
    args = parser.parse_args()
    output = args.output.resolve()
    build_kpis([path.resolve() for path in args.input] or batch_folders(), output, args.allow_incomplete)
    print(f"Verified metrics and run outcomes in {output}")


if __name__ == "__main__":
    main()
