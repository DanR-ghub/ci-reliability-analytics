import argparse
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPRESSION = ROOT / "powerbi/PilotRecovery.SemanticModel/definition/expressions.tmdl"
RUNS_QUERY = """
select fixture, repository, workflow_id, run_id, run_created_at, initially_failed, recovered
from analytics.run_recovery
order by fixture, run_id
"""
PORTFOLIO_REPOS = {"microsoft/TypeScript", "google/guava", "docker/compose"}


def m_text(value):
    if value is None:
        return "null"
    escaped = value.replace('"', '""').replace("#(", "#(#)(")
    escaped = escaped.replace("\r", "#(cr)").replace("\n", "#(lf)").replace("\t", "#(tab)")
    return f'"{escaped}"'


def replace_expression(path, name, body):
    """Replace one expression's M code and keep the rest of the file as Power BI Desktop saved it."""
    content = path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in content else "\n"
    pattern = rf"(?ms)^expression {name} =.*?(?=^\tlineageTag: )"
    updated, count = re.subn(pattern, lambda _: f"expression {name} =\n{body}", content.replace("\r\n", "\n"))
    if count != 1:
        raise ValueError(f"Expected one {name} expression in {path.name}, found {count}")
    path.write_bytes(updated.replace("\n", newline).encode("utf-8"))


def export_snapshot(rows, destination):
    entries = []
    for fixture, repository, workflow, run_id, created, failed, recovered in rows:
        if isinstance(created, str):
            created = datetime.fromisoformat(created)
        if created.utcoffset() is None:
            raise ValueError(f"Expected a timezone-aware creation timestamp for {fixture}/{run_id}")
        day = created.astimezone(timezone.utc).date()
        sample = "Portfolio" if repository in PORTFOLIO_REPOS else "Control"
        fields = [sample, fixture, repository, str(workflow) if workflow is not None else None, str(run_id)]
        literals = [m_text(value) for value in fields]
        literals.extend((f"#date({day.year}, {day.month}, {day.day})", str(failed), str(recovered)))
        entries.append("\t\t\t\t\t{" + ", ".join(literals) + "}")
    if not entries:
        raise ValueError("The verified run model contains no rows")

    replace_expression(
        destination,
        "PilotRows",
        "\t\tlet\n"
        "\t\t\tSource = #table(\n"
        "\t\t\t\ttype table [Sample = text, Fixture = text, Repository = nullable text,\n"
        "\t\t\t\t\tWorkflowID = nullable text, RunID = text, UTCDate = date,\n"
        "\t\t\t\t\tInitiallyFailed = number, Recovered = number],\n"
        "\t\t\t\t{\n" + ",\n".join(entries) + "\n"
        "\t\t\t\t}\n"
        "\t\t\t),\n"
        "\t\t\tTyped = Table.TransformColumnTypes(Source, {{\"InitiallyFailed\", Int64.Type}, {\"Recovered\", Int64.Type}})\n"
        "\t\tin\n"
        "\t\t\tTyped\n",
    )
    return len(entries)


def main():
    parser = argparse.ArgumentParser(description="Embed the verified SQL pilot snapshot in Power BI.")
    parser.add_argument("database", type=Path, help="DuckDB database produced by scripts/run_pilot.py")
    args = parser.parse_args()

    import duckdb

    with duckdb.connect(str(args.database), read_only=True) as connection:
        rows = connection.execute(RUNS_QUERY).fetchall()
    count = export_snapshot(rows, EXPRESSION)
    print(f"Embedded {count} run rows in {EXPRESSION}")


if __name__ == "__main__":
    main()
