import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = (
    """create table raw.runs (
        fixture varchar not null,
        source_kind varchar not null check (source_kind in ('github_actions', 'synthetic')),
        repository varchar,
        workflow_id bigint,
        run_id bigint not null,
        head_sha varchar,
        created_at timestamptz not null,
        latest_attempt integer not null check (latest_attempt > 0),
        primary key (fixture, run_id)
    )""",
    """create table raw.attempts (
        fixture varchar not null,
        run_id bigint not null,
        run_attempt integer not null check (run_attempt > 0),
        status varchar not null check (status = 'completed'),
        conclusion varchar not null,
        run_started_at timestamptz not null,
        primary key (fixture, run_id, run_attempt)
    )""",
    """create table raw.jobs (
        fixture varchar not null,
        run_id bigint not null,
        run_attempt integer not null,
        job_id bigint not null,
        status varchar not null check (status = 'completed'),
        conclusion varchar not null,
        started_at timestamptz,
        completed_at timestamptz,
        primary key (fixture, run_id, run_attempt, job_id)
    )""",
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def insert_rows(connection, table, columns, rows):
    if rows:
        names = ", ".join(columns)
        placeholders = ", ".join("?" for _ in columns)
        connection.executemany(f"insert into raw.{table} ({names}) values ({placeholders})", rows)


def load_fixtures(connection, directory, expected):
    fixtures = {path.name: path for path in directory.glob("*.json") if path.name != "expected.json"}
    if not fixtures or fixtures.keys() != expected.keys():
        raise ValueError("The fixture filenames must match the entries in expected.json")

    for statement in SCHEMA:
        connection.execute(statement)
    for name, path in sorted(fixtures.items()):
        snapshot = read_json(path)
        if snapshot["schema_version"] != 1:
            raise ValueError(f"Unsupported schema version in {name}")
        source = snapshot["source"]
        project = (source["kind"], source.get("repository"), source.get("workflow_id"))
        run_fields = ("run_id", "head_sha", "created_at", "latest_attempt")
        insert_rows(
            connection, "runs", ("fixture", "source_kind", "repository", "workflow_id", *run_fields),
            [(name, *project, *(record[field] for field in run_fields)) for record in snapshot["runs"]],
        )
        for table, fields in (
            ("attempts", ("run_id", "run_attempt", "status", "conclusion", "run_started_at")),
            ("jobs", ("run_id", "run_attempt", "job_id", "status", "conclusion", "started_at", "completed_at")),
        ):
            insert_rows(
                connection, table, ("fixture", *fields),
                [(name, *(record[field] for field in fields)) for record in snapshot[table]],
            )


def load_ingested(connection, source):
    quoted_path = str(source).replace("'", "''")
    connection.execute(f"attach '{quoted_path}' as ingest_source (read_only)")
    pending = connection.execute("select pending_mode from ingest_source.ingestion.progress").fetchone()
    if pending is None or pending[0] is not None:
        raise ValueError("Finish the pending ingestion batch before building its KPIs")
    for statement in SCHEMA:
        connection.execute(statement)
    for table in ("runs", "attempts", "jobs"):
        connection.execute(f"insert into raw.{table} select * from ingest_source.raw.{table}")
    connection.execute("detach ingest_source")


def verify_recovery_rates(connection, expected):
    rows = connection.execute(
        """select fixture, runs, initially_failed_runs, recovered_runs, recovery_rate
        from analytics.recovery_rate order by fixture"""
    ).fetchall()
    if expected is None:
        return rows
    if len(rows) != len(expected) or {row[0] for row in rows} != expected.keys():
        raise ValueError("Unexpected fixture coverage in the KPI table")

    for fixture, runs, failed, recovered, rate in rows:
        counts = expected[fixture]
        expected_failed = counts["initially_failed_runs"]
        expected_recovered = counts["recovered_runs"]
        expected_rate = expected_recovered / expected_failed if expected_failed else None
        if (runs, failed, recovered, rate) != (counts["runs"], expected_failed, expected_recovered, expected_rate):
            raise ValueError(f"Unexpected recovery KPI for {fixture}: {rows}")
    return rows


def build_dbt(database, scratch, *, selection=None, variables=None, command=("build",)):
    profile = {
        "ci_reliability": {
            "target": "local",
            # Dates and periods are computed in UTC on every computer.
            "outputs": {"local": {"type": "duckdb", "path": database.name, "schema": "analytics",
                                  "settings": {"timezone": "UTC"}}},
        },
    }
    (scratch / "profiles.yml").write_text(json.dumps(profile), encoding="utf-8")
    command = [
        sys.executable, "-c", "from dbt.cli.main import cli; cli()", *command,
        "--project-dir", str(ROOT / "dbt"), "--profiles-dir", str(scratch),
        "--target-path", str(scratch / "target"), "--log-path", str(scratch / "logs"),
        "--no-send-anonymous-usage-stats",
    ]
    if selection:
        command.extend(["--select", selection])
    if variables:
        command.extend(["--vars", json.dumps(variables)])
    subprocess.run(command, cwd=scratch, check=True)


def run_pipeline(fixture_dir, output, ingested=None):
    import duckdb

    if ingested is not None and (not ingested.is_file() or ingested == output):
        raise ValueError("Choose an existing ingestion database and a separate output database")
    expected = None if ingested is not None else read_json(fixture_dir / "expected.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="pilot-", dir=output.parent) as temporary:
        scratch = Path(temporary)
        database = scratch / output.name
        with duckdb.connect(str(database)) as connection:
            connection.execute("create schema raw")
            if ingested is None:
                load_fixtures(connection, fixture_dir, expected)
            else:
                load_ingested(connection, ingested)

        build_dbt(database, scratch)
        with duckdb.connect(str(database), read_only=True) as connection:
            rows = verify_recovery_rates(connection, expected)
        os.replace(database, output)

    print("Fixture | Runs | Initially failed | Recovered | Recovery rate")
    for fixture, runs, failed, recovered, rate in rows:
        value = f"{rate:.1%}" if rate is not None else "N/A"
        print(f"{fixture} | {runs} | {failed} | {recovered} | {value}")
    print(f"Verified database: {output}")


def main():
    parser = argparse.ArgumentParser(description="Build and verify the local pilot recovery KPI.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--fixtures", type=Path, default=ROOT / "data" / "pilot")
    source.add_argument("--ingested", type=Path, help="Build KPIs from a completed GitHub ingestion database")
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "local" / "pilot.duckdb")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix.lower() != ".duckdb":
        parser.error("--output must be a .duckdb file")
    if args.ingested and output == (ROOT / "data" / "local" / "pilot.duckdb").resolve():
        parser.error("--ingested requires a separate --output; keep the fixture database intact")
    ingested = args.ingested.resolve() if args.ingested is not None else None
    run_pipeline(args.fixtures.resolve(), output, ingested)


if __name__ == "__main__":
    main()
