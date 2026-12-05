"""Write every report table to data/gold as a CSV file, the one source of the Power BI report and the browser report.

Each file has a header row, UTF-8 text, and LF line endings. Times are in UTC in ISO 8601, such as
2026-11-23T14:05:00Z, and rows are sorted, so the same data always gives the same files.
"""

import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "data/gold"


def column_expression(name, kind):
    if kind == "TIMESTAMP WITH TIME ZONE":
        return f"strftime({name}, '%Y-%m-%dT%H:%M:%SZ') as {name}"
    return name


def export(db, folder=GOLD):
    folder.mkdir(parents=True, exist_ok=True)
    tables = [row[0] for row in db.execute(
        "select table_name from duckdb_tables() where schema_name = 'report' order by table_name").fetchall()]
    if not tables:
        raise ValueError("The database has no report tables. Build it with scripts/run_rerun_kpis.py")
    missing = db.execute(
        "select count(*) from report.report_failed_runs where recovered and seconds_to_green is null").fetchone()[0]
    if missing:
        raise ValueError("Run rerun_study/capture_recovery_times.py first. Some recovered runs have no time to green.")
    for old in folder.glob("*.csv"):
        if old.stem not in tables:
            old.unlink()
    counts = {}
    for table in tables:
        columns = db.execute(
            "select column_name, data_type from duckdb_columns() where schema_name = 'report' and table_name = ? "
            "order by column_index", [table]).fetchall()
        select = ", ".join(column_expression(name, kind) for name, kind in columns)
        path = folder / f"{table}.csv"
        db.execute(f"copy (select {select} from report.{table} order by all) to '{path.as_posix()}' (header, delimiter ',')")
        counts[table] = db.execute(f"select count(*) from report.{table}").fetchone()[0]
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="DuckDB database produced by scripts/run_rerun_kpis.py")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        for table, count in export(db).items():
            print(f"Wrote {count:,} rows to data/gold/{table}.csv")


if __name__ == "__main__":
    main()
