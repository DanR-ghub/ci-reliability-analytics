"""Embed the rerun study results in the offline Power BI model."""

import argparse
import base64
import json
import re
import zlib
from pathlib import Path
from textwrap import wrap

import duckdb


ROOT = Path(__file__).resolve().parents[1]
EXPRESSIONS = ROOT / "powerbi/RerunStudy.SemanticModel/definition/expressions.tmdl"
PROJECTS = {
    "microsoft/vscode": "VS Code (Microsoft)", "pytorch/pytorch": "PyTorch (Meta)",
    "angular/angular": "Angular (Google)", "vercel/next.js": "Next.js", "apache/airflow": "Airflow",
    "python/cpython": "CPython", "containerd/containerd": "containerd", "moby/moby": "Moby",
    "trinodb/trino": "Trino", "netty/netty": "Netty",
}
STARTED_BY = "case {} when true then 'Bot' when false then 'Person' end"
RESULT = "upper({0}[1]) || replace({0}[2:], '_', ' ')"
# Each table lists its columns with their Power Query types and the query that fills them.
TABLES = {
    "ProjectRows": ({
        "Repository": "type text", "Project": "type text", "Listed Runs": "Int64.Type", "All Jobs Read": "type logical",
    }, """
        select k.repository, k.repository, k.observed_runs,
            not exists (from analytics.reruns_after_failure r where r.repository = k.repository and not r.has_job_listing)
        from analytics.rerun_workflow_kpis as k
        order by k.repository
    """),
    "RunRows": ({
        "Run ID": "type text", "Repository": "type text", "Created UTC": "type datetime",
        "In Cost Period": "type logical", "Rerun": "type logical",
        "Recovered": "type logical", "Started By": "type text", "Seconds to Green": "Int64.Type",
    }, f"""
        select r.run_id::varchar, r.repository, strftime(r.created_at, '%Y-%m-%dT%H:%M:%S'),
            r.created_at >= c.window_end - interval 56 days,
            r.rerun_initial_failure, r.recovered, {STARTED_BY.format('f.by_bot')},
            t.seconds_to_green
        from analytics.rerun_run_outcomes as r
        join rerun_input.cohorts as c using (repository, workflow_id)
        left join analytics.reruns_after_failure as f on f.run_id = r.run_id and f.rerun_number = 1
        left join analytics.rerun_recovery_times as t on t.run_id = r.run_id
        where r.initially_failed
        order by r.repository, r.run_id
    """),
    "RerunRows": ({
        "Rerun Key": "type text", "Run ID": "type text", "Rerun": "Int64.Type", "Started UTC": "type datetime",
        "Started By": "type text", "Result": "type text", "Previous Result": "type text",
    }, f"""
        -- Number 0 is the original run that failed.
        select a.run_id || '/' || a.run_attempt, a.run_id::varchar, coalesce(r.rerun_number, 0),
            strftime(a.run_started_at, '%Y-%m-%dT%H:%M:%S'),
            case when r.run_id is null then 'Pull request' else {STARTED_BY.format('r.by_bot')} end,
            {RESULT.format('a.conclusion')}, {RESULT.format('r.previous_conclusion')}
        from rerun_input.attempts as a
        join analytics.rerun_run_outcomes as o using (repository, workflow_id, run_id)
        left join analytics.reruns_after_failure as r using (repository, workflow_id, run_id, run_attempt)
        where o.rerun_initial_failure and (r.run_id is not null or a.run_attempt = 1)
        order by a.repository, a.run_id, a.run_attempt
    """),
    "JobRows": ({
        "Rerun Key": "type text", "Job": "type text", "Machine": "type text",
        "Result": "type text", "Seconds": "Int64.Type", "Cost USD": "type number",
    }, f"""
        select o.run_id || '/' || o.run_attempt, j.name,
            case when c.usd is not null then c.label when c.job_id is not null then 'Own machine' end,
            {RESULT.format('o.conclusion')}, o.job_execution_seconds, c.usd::double
        from analytics.rerun_job_outcomes as o
        join rerun_input.jobs as j using (repository, workflow_id, run_id, run_attempt, job_id)
        left join analytics.rerun_job_costs as c using (repository, workflow_id, run_id, run_attempt, job_id)
        where o.initially_failed and o.start_attribution = 'started_in_attempt' and o.conclusion <> 'skipped'
        order by o.repository, o.run_id, o.run_attempt, o.job_id
    """),
    # Jobs under a minute mostly collect the results of other jobs and start again every time.
    "RepeatedJobRows": ({
        "Repository": "type text", "Job": "type text", "Reruns With Job": "Int64.Type", "Partial Reruns": "Int64.Type",
        "Rank": "Int64.Type",
    }, """
        select repository, job_name, repeated_in, partial_reruns,
            row_number() over (partition by repository order by repeated_in desc, job_name) as position
        from analytics.rerun_repeated_jobs
        where median_seconds >= 60
        qualify position <= 10
        order by repository, position
    """),
    "RandomFailureRows": ({
        "Repository": "type text", "Job": "type text", "Failed Runs": "Int64.Type", "Passed Runs": "Int64.Type",
        "Rank": "Int64.Type",
    }, """
        select repository, job_name, failures_run_again, random_failures,
            row_number() over (partition by repository order by random_failures desc, job_name) as position
        from analytics.rerun_random_failures
        where median_seconds >= 60
        order by repository, position
    """),
    "RecommendationRows": ({
        "Repository": "type text", "Recommendation": "type text", "Reason": "type text",
    }, "select repository, recommendation, reason from analytics.rerun_recommendations order by all"),
}


def table_expression(columns, rows):
    body = json.dumps(rows, separators=(",", ":")).encode("utf-8")
    compressed = zlib.compressobj(level=9, wbits=-15)
    encoded = base64.b64encode(compressed.compress(body) + compressed.flush()).decode("ascii")
    chunks = ",\n".join(f'\t\t\t\t"{chunk}"' for chunk in wrap(encoded, 8192))
    names = ", ".join(f'"{name}"' for name in columns)
    types = ", ".join(f'{{"{name}", {kind}}}' for name, kind in columns.items())
    return (
        "\t\tlet\n"
        "\t\t\tEncoded = Text.Combine({\n" + chunks + "\n\t\t\t}),\n"
        "\t\t\tValues = Json.Document(Binary.Decompress(Binary.FromText(Encoded, BinaryEncoding.Base64), Compression.Deflate)),\n"
        f"\t\t\tRows = Table.FromRows(Values, {{{names}}}),\n"
        f'\t\t\tTyped = Table.TransformColumnTypes(Rows, {{{types}}}, "en-US")\n'
        "\t\tin\n"
        "\t\t\tTyped\n"
    )


def replace_expression(path, name, body):
    """Replace one expression's M code and keep the rest of the file as Power BI Desktop saved it."""
    content = path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in content else "\n"
    pattern = rf"(?ms)^expression {name} =.*?(?=^\tlineageTag: )"
    updated, count = re.subn(pattern, lambda _: f"expression {name} =\n{body}", content.replace("\r\n", "\n"))
    if count != 1:
        raise ValueError(f"Expected one {name} expression in {path.name}, found {count}")
    path.write_bytes(updated.replace("\n", newline).encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="DuckDB database produced by scripts/run_rerun_kpis.py")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        for name, (columns, query) in TABLES.items():
            rows = [list(row) for row in db.execute(query).fetchall()]
            if name == "ProjectRows":
                for row in rows:
                    row[1] = PROJECTS[row[0]]
            if name == "RunRows" and any(recovered and seconds is None for *_, recovered, _, seconds in rows):
                raise ValueError("Run rerun_study/capture_recovery_times.py first. Some recovered runs have no time to green.")
            replace_expression(EXPRESSIONS, name, table_expression(columns, rows))
            print(f"Embedded {len(rows):,} rows in {name}")


if __name__ == "__main__":
    main()
