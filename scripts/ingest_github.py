import argparse
import os
import re
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb

from github_actions_api import GitHubActions
from run_pilot import SCHEMA, insert_rows


PROGRESS_SCHEMA = """
create table ingestion.progress (
    singleton boolean primary key check (singleton),
    repository varchar not null,
    workflow_id bigint not null,
    coverage_start timestamptz,
    complete_through timestamptz,
    pending_mode varchar,
    pending_start timestamptz,
    pending_end timestamptz,
    check ((coverage_start is null) = (complete_through is null)),
    check ((pending_mode is null) = (pending_start is null) and
           (pending_start is null) = (pending_end is null))
)
"""
JOB_EXCLUSIONS_SCHEMA = """
create table if not exists ingestion.job_exclusions (
    fixture varchar,
    run_id bigint,
    run_attempt integer,
    job_id bigint,
    status varchar,
    conclusion varchar,
    started_at timestamptz,
    completed_at timestamptz,
    primary key (fixture, run_id, run_attempt, job_id)
)
"""
ATTEMPT_COLUMNS = ("fixture", "run_id", "run_attempt", "status", "conclusion", "run_started_at")
JOB_COLUMNS = ("fixture", "run_id", "run_attempt", "job_id", "status",
               "conclusion", "started_at", "completed_at")


@contextmanager
def transaction(connection):
    connection.begin()
    try:
        yield
    except BaseException:
        connection.rollback()
        raise
    else:
        connection.commit()


def parse_utc(value):
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() is None or stamp.microsecond:
        raise ValueError("Use a timestamp with a time zone and whole seconds")
    return stamp.astimezone(timezone.utc)


def check_source(connection, repository, workflow_id):
    tables = connection.execute(
        "select table_schema, table_name from information_schema.tables where table_catalog = current_database()"
    ).fetchall()
    if ("ingestion", "progress") not in tables:
        if tables:
            raise ValueError("Choose a separate database for GitHub ingestion")
        with transaction(connection):
            connection.execute("create schema if not exists raw")
            connection.execute("create schema if not exists ingestion")
            for table in SCHEMA:
                connection.execute(table)
            connection.execute(PROGRESS_SCHEMA)
            connection.execute(
                "insert into ingestion.progress (singleton, repository, workflow_id) values (true, ?, ?)",
                [repository, workflow_id],
            )
    row = connection.execute(
        """select repository, workflow_id, coverage_start, complete_through,
                  pending_mode, pending_start, pending_end from ingestion.progress"""
    ).fetchone()
    if row[:2] != (repository, workflow_id):
        raise ValueError("The ingestion database belongs to a different repository or workflow")
    return row[2:]


def select_window(progress, mode, since, until, lookback):
    coverage, checkpoint, pending_mode, start, end = progress
    if pending_mode:
        if pending_mode != mode or (since is not None and since != start) or (until is not None and until != end):
            raise ValueError(f"Resume the pending {pending_mode} batch from {start} to {end} before changing the window")
        return start, end

    if mode == "rebuild" and checkpoint is not None:
        raise ValueError("A full rebuild requires a new ingestion database")
    if mode == "incremental" and checkpoint is not None:
        if since is not None:
            raise ValueError("Omit --since after bootstrap, or use backfill for an explicit interval")
        since = max(coverage, checkpoint - lookback)

    end = until if until is not None else datetime.now(timezone.utc).replace(microsecond=0)
    if since is None or since >= end:
        raise ValueError("Choose a starting timestamp before the end of the window")
    if mode == "incremental" and checkpoint is not None and end < checkpoint:
        raise ValueError("The incremental end cannot be earlier than the checkpoint")
    return since, end


def is_loadable_job(job):
    return job["status"] == "completed" and job["conclusion"] is not None


def add_run(connection, api, source_url, repository, workflow_id, run):
    run_id, latest = run["id"], run["run_attempt"]
    if run["workflow_id"] != workflow_id or run["status"] != "completed" or latest < 1:
        raise ValueError(f"Unexpected run record for {run_id}")
    fixture = f"{repository}@{workflow_id}"
    stored = connection.execute(
        """select r.latest_attempt, a.conclusion
        from raw.runs as r join raw.attempts as a
            on a.fixture = r.fixture and a.run_id = r.run_id and a.run_attempt = r.latest_attempt
        where r.fixture = ? and r.run_id = ?""", [fixture, run_id]
    ).fetchone()
    conclusion = run.get("conclusion")
    refresh_latest = stored is not None and stored[0] == latest and conclusion is not None and stored[1] != conclusion
    first_attempt = latest if refresh_latest else (stored[0] if stored else 0) + 1
    if first_attempt > latest:
        return False

    attempts, jobs, excluded_jobs = [], [], []
    for number in range(first_attempt, latest + 1):
        attempt = api.attempt(source_url, run_id, number)
        if attempt["id"] != run_id or attempt["run_attempt"] != number:
            raise ValueError(f"Unexpected attempt payload for run {run_id}, attempt {number}")
        if number == latest and conclusion is not None and attempt["conclusion"] != conclusion:
            raise RuntimeError(f"GitHub changed the latest conclusion for run {run_id}; retry the batch")
        attempts.append((fixture, run_id, number, attempt["status"], attempt["conclusion"], attempt["run_started_at"]))
        for job in api.jobs(source_url, run_id, number):
            if job["run_id"] != run_id:
                raise ValueError(f"Unexpected job payload for run {run_id}, attempt {number}")
            destination = jobs if is_loadable_job(job) else excluded_jobs
            destination.append((fixture, run_id, number, job["id"], job["status"], job["conclusion"],
                                job["started_at"], job["completed_at"]))

    with transaction(connection):
        if refresh_latest:
            for table in ("raw.jobs", "ingestion.job_exclusions", "raw.attempts"):
                connection.execute(f"delete from {table} where fixture = ? and run_id = ? and run_attempt = ?",
                                   [fixture, run_id, latest])
        connection.execute(
            """insert or replace into raw.runs values (?, 'github_actions', ?, ?, ?, ?, ?, ?)""",
            [fixture, repository, workflow_id, run_id, run["head_sha"], run["created_at"], latest],
        )
        insert_rows(connection, "attempts", ATTEMPT_COLUMNS, attempts)
        insert_rows(connection, "jobs", JOB_COLUMNS, jobs)
        if excluded_jobs:
            connection.executemany(
                "insert into ingestion.job_exclusions values (?, ?, ?, ?, ?, ?, ?, ?)", excluded_jobs,
            )
    return True


def ingest(database, api, repository, workflow_id, mode, since=None, until=None, *, lookback_days=7):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository) or any(
        part in {".", ".."} for part in repository.split("/")
    ):
        raise ValueError("Use a GitHub repository in OWNER/REPO format")
    if workflow_id < 1 or lookback_days < 1:
        raise ValueError("Workflow ID and lookback days must be positive")
    if database.suffix.lower() != ".duckdb":
        raise ValueError("The ingestion database must be a .duckdb file")

    repository = repository.lower()
    source_url = f"https://api.github.com/repos/{repository}/actions"
    database.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(database)) as connection:
        connection.execute("set timezone = 'UTC'")
        progress = check_source(connection, repository, workflow_id)
        start, end = select_window(progress, mode, since, until, timedelta(days=lookback_days))
        if mode == "rebuild" and not progress[2] and connection.execute("select count(*) from raw.runs").fetchone()[0]:
            raise ValueError("A full rebuild requires a new ingestion database")
        connection.execute(JOB_EXCLUSIONS_SCHEMA)
        connection.execute(
            "update ingestion.progress set pending_mode = ?, pending_start = ?, pending_end = ?",
            [mode, start, end],
        )
        changed = 0
        for run in api.completed_runs(source_url, workflow_id, start, end):
            if not start <= parse_utc(run["created_at"]) < end:
                raise ValueError(f"GitHub returned run {run['id']} outside the requested window")
            changed += add_run(connection, api, source_url, repository, workflow_id, run)
        with transaction(connection):
            if mode in {"incremental", "rebuild"}:
                connection.execute(
                    """update ingestion.progress set coverage_start = coalesce(coverage_start, ?),
                              complete_through = ?""",
                    [start, end],
                )
            connection.execute("update ingestion.progress set pending_mode = null, pending_start = null, pending_end = null")
    return changed, start, end


def main():
    parser = argparse.ArgumentParser(description="Collect completed GitHub Actions runs into a resumable DuckDB store.")
    parser.add_argument("mode", choices=("incremental", "backfill", "rebuild"))
    parser.add_argument("--repository", required=True)
    parser.add_argument("--workflow-id", required=True, type=int)
    parser.add_argument("--database", required=True, type=Path)
    parser.add_argument("--since", type=parse_utc, help="Inclusive UTC start; required for bootstrap, backfill, and rebuild")
    parser.add_argument("--until", type=parse_utc, help="Exclusive UTC end; defaults to the current time")
    parser.add_argument("--lookback-days", type=int, default=7)
    args = parser.parse_args()
    try:
        changed, start, end = ingest(
            args.database.resolve(), GitHubActions(os.getenv("GITHUB_TOKEN")), args.repository,
            args.workflow_id, args.mode, args.since, args.until, lookback_days=args.lookback_days,
        )
    except (ValueError, RuntimeError, duckdb.Error) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.mode}: {changed} runs added or updated in [{start.isoformat()}, {end.isoformat()})")
    with duckdb.connect(str(args.database.resolve()), read_only=True) as db:
        exclusions = db.execute("select count(*) from ingestion.job_exclusions").fetchone()[0]
    if exclusions:
        print(f"Excluded job rows in this store: {exclusions}. See ingestion.job_exclusions for details.")


if __name__ == "__main__":
    main()
