"""Write the browser version of the report.

The script exports one row for each failed run to site/data.json. site/app.js turns these rows into the report,
both in the browser, where the filters work, and here, through Node.js, for the first view of index.html.
It also writes one page of runs for each project.
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from html import escape
from pathlib import Path

import duckdb

from export_powerbi import PROJECTS, ROOT
from write_project_pages import duration, rows

SITE = ROOT / "site"
REPOSITORY = "https://github.com/DanR-ghub/ci-reliability-analytics"
ADDRESS = "https://danr-ghub.github.io/ci-reliability-analytics/"
NUMBERS = REPOSITORY + "/blob/main/docs/analysis/recommendations/"
SECTIONS = [("results", "Results"), ("cost", "Cost of reruns"), ("random", "Random failures"),
            ("recommendations", "Recommendations"), ("runs", "Run evidence")]
# A small icon for each page in the side menu.
PAGE_ICONS = {
    "results": '<path d="M4 20h16M7 16v-5M12 16V6M17 16v-8"/>',
    "cost": '<circle cx="12" cy="12" r="9"/><path d="M14.8 9.2A3 3 0 0 0 12 8c-1.7 0-2.8.9-2.8 2s1.1 1.6 2.8 2 2.8.9 2.8 2-1.1 2-2.8 2a3 3 0 0 1-2.8-1.2M12 6v2M12 16v2"/>',
    "random": '<path d="M16 4h4v4M4 20 20 4M20 16v4h-4M15 15l5 5M4 4l5 5"/>',
    "recommendations": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
    "runs": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
}
SAMPLES = {"pytorch/pytorch": "PyTorch is a random sample of 10,000 of its 31,902 runs."}
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' "
        "rx='6' fill='%23205063'/%3E%3Ctext x='16' y='21' font-family='Segoe UI,sans-serif' font-size='13' font-weight='600' "
        "fill='white' text-anchor='middle'%3ECI%3C/text%3E%3C/svg%3E")

PROJECT_ROWS = """
    select k.repository, c.window_start::date as window_start, (c.window_end - interval 1 day)::date as window_end,
        not exists (from analytics.reruns_after_failure r where r.repository = k.repository and not r.has_job_listing)
            as all_jobs_read
    from analytics.rerun_workflow_kpis as k
    join rerun_input.cohorts as c using (repository, workflow_id)
    order by k.repository
"""
# All runs by day, for the number of workflow runs.
DAILY_RUNS = """
    select repository, r.created_at::date as day, count(*) as runs
    from analytics.rerun_run_outcomes as r
    group by all
    order by all
"""
# One row for each failed run. Costs, hours, and reruns count only in the last 56 days of each project.
FAILED_RUNS = """
    with reruns as (
        select run_id, count(*) as reruns, any_value(first_rerun_by_bot) as by_bot,
            any_value(conclusion = 'success') filter (where rerun_number = 1 and previous_conclusion = 'failure') as first_success,
            any_value(conclusion = 'success') filter (where rerun_number = 2 and previous_conclusion = 'failure') as second_success
        from analytics.reruns_after_failure
        group by run_id
    ),
    costs as (
        select run_id, sum(usd)::double as usd,
            coalesce(sum(job_execution_seconds) filter (where usd is not null), 0) as priced_seconds,
            coalesce(sum(job_execution_seconds) filter (where usd is null), 0) as own_seconds
        from analytics.rerun_job_costs
        group by run_id
    )
    select r.repository, r.run_id, r.created_at::date as day,
        r.created_at >= c.window_end - interval 56 days as in_cost_period,
        r.rerun_initial_failure as rerun, r.recovered, t.seconds_to_green,
        case e.by_bot when true then 'B' when false then 'P' else '' end as started_by,
        e.first_success, e.second_success, coalesce(e.reruns, 0) as reruns,
        coalesce(k.usd, 0) as usd, coalesce(k.priced_seconds, 0) as priced_seconds, coalesce(k.own_seconds, 0) as own_seconds
    from analytics.rerun_run_outcomes as r
    join rerun_input.cohorts as c using (repository, workflow_id)
    left join reruns as e using (run_id)
    left join costs as k using (run_id)
    left join analytics.rerun_recovery_times as t using (run_id)
    where r.initially_failed
    order by r.repository, r.created_at, r.run_id
"""
# Jobs under a minute mostly collect the results of other jobs, so the report leaves them out.
RANDOM_CASES = """
    select run_id, job_name, passed
    from analytics.rerun_random_failure_cases
    where median_seconds >= 60
    order by run_id, job_name
"""
PARTIAL_RERUNS = """
    select run_id, run_attempt
    from analytics.rerun_partial_reruns
    order by run_id, run_attempt
"""
# Each job counts once in a partial rerun, as in rerun_repeated_jobs.
REPEATED_JOB_STARTS = """
    select distinct s.run_id, s.run_attempt, s.job_name
    from analytics.rerun_repeated_job_starts as s
    join analytics.rerun_repeated_jobs as j using (repository, workflow_id, job_name)
    where j.median_seconds >= 60
    order by all
"""
# The ten jobs of each project that the Power BI report can show.
TOP_REPEATED_JOBS = """
    select repository, job_name, repeated_in, partial_reruns
    from analytics.rerun_repeated_jobs
    where median_seconds >= 60 and partial_reruns >= 100
    qualify row_number() over (partition by repository order by repeated_in desc, job_name) <= 10
    order by repository, repeated_in desc, job_name
"""
RUNS = """
    select r.repository, r.run_id, r.created_at, r.recovered, t.seconds_to_green,
        case f.by_bot when true then 'Bot' when false then 'Person' end as started_by,
        (select count(*) from analytics.reruns_after_failure as a where a.run_id = r.run_id) as reruns
    from analytics.rerun_run_outcomes as r
    left join analytics.reruns_after_failure as f on f.run_id = r.run_id and f.rerun_number = 1
    left join analytics.rerun_recovery_times as t on t.run_id = r.run_id
    where r.rerun_initial_failure
    order by r.repository, r.created_at desc, r.run_id
"""


def number(value):
    return f"{value:,}"


def name(repository):
    return repository.split("/")[1]


def version(path):
    """A short hash of the file, so browsers load a new version instead of the one they cached."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:10]


# The theme switch. header.js shows it, so it stays hidden when JavaScript is off.
THEME_BUTTON = ('<button class="theme" type="button" aria-pressed="true" title="Dark theme" hidden>'
                '<span class="sr">Dark theme</span>'
                '<svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/>'
                '<path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
                '<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/></svg>'
                '</button>')
# The menu of pages on a phone. Without JavaScript the pages stay a row of links instead.
MENU_BUTTON = ('<button class="menu" type="button" aria-expanded="false" aria-controls="pages" hidden>'
               '<span class="sr">Pages</span>'
               '<svg class="bars-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
               '<svg class="close-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>'
               '</button>')


def page(title, description, body, depth=0, script=False, current=""):
    up = "../" * depth
    mark = lambda anchor: ' aria-current="page"' if anchor == current else ""
    # On the report itself the links only change the page, so they keep the address of the page it was opened at.
    links = "".join(f'<a href="{up + "index.html" if depth else ""}#{anchor}" data-page="{anchor}"{mark(anchor)}>'
                    f'<svg viewBox="0 0 24 24" aria-hidden="true">{PAGE_ICONS[anchor]}</svg>{label}</a>'
                    for anchor, label in SECTIONS)
    url = ADDRESS + ("" if not depth else "runs/")
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark" data-version="{version(SITE / 'data.json')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<link rel="icon" href="{ICON}">
<link rel="stylesheet" href="{up}style.css?v={version(SITE / 'style.css')}">
<script src="{up}header.js?v={version(SITE / 'header.js')}"></script>
{f'<script type="module" src="app.js?v={version(SITE / "app.js")}"></script>' if script else ''}
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="top">
<a class="brand" href="{up}index.html"><span class="mark" aria-hidden="true">CI</span> CI reliability</a>
{THEME_BUTTON}
{MENU_BUTTON}
</header>
<div class="layout">
<nav class="side" id="pages" aria-label="Pages">{links}</nav>
<main id="main">
{body}
</main>
</div>
<footer>
<p>Data from the GitHub Actions API. <a href="{REPOSITORY}">Source code and method on GitHub</a> ·
<a href="{REPOSITORY}/raw/main/powerbi/RerunStudy.pbix">Power BI report</a></p>
</footer>
</body>
</html>
"""


def table(caption, head, body, numeric):
    """A table in a region that scrolls sideways on small screens and can be reached with the keyboard."""
    align = lambda i: ' class="num"' if i in numeric else ""
    cells = "".join(f'<th scope="col"{align(i)}>{h}</th>' for i, h in enumerate(head))
    lines = [f'<tr><th scope="row">{first}</th>' + "".join(f"<td{align(i)}>{cell}</td>" for i, cell in enumerate(rest, 1))
             + "</tr>" for first, *rest in body]
    key = re.sub(r"[^a-z0-9]+", "-", caption.lower()).strip("-")
    return (f'<h3 class="table-title" id="{key}">{caption}</h3>'
            f'<div class="scroll" role="region" aria-labelledby="{key}" tabindex="0">'
            f'<table aria-labelledby="{key}"><thead><tr>{cells}</tr></thead>'
            f"<tbody>{''.join(lines)}</tbody></table></div>")


def tiles(items):
    return '<dl class="tiles">' + "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in items) + "</dl>"


def columns(records, names):
    """Store rows as one list for each column, which keeps the file small."""
    return {key: [record[key] for record in records] for key in names}


def export(db):
    projects = rows(db, PROJECT_ROWS)
    index = {project["repository"]: i for i, project in enumerate(projects)}
    start = min(project["window_start"] for project in projects)
    day = lambda value: (value - start).days
    failed = rows(db, FAILED_RUNS)
    position = {run["run_id"]: i for i, run in enumerate(failed)}
    cases = rows(db, RANDOM_CASES)
    partials = rows(db, PARTIAL_RERUNS)
    partial_index = {(r["run_id"], r["run_attempt"]): i for i, r in enumerate(partials)}
    starts = rows(db, REPEATED_JOB_STARTS)
    jobs = sorted({case["job_name"] for case in cases} | {job_start["job_name"] for job_start in starts})
    job_index = {job: i for i, job in enumerate(jobs)}
    flag = lambda value: None if value is None else int(value)
    for run in failed:
        run.update(project=index[run["repository"]], day=day(run["day"]), run_id=str(run["run_id"]) if run["rerun"] else "",
                   in_cost_period=int(run["in_cost_period"]), rerun=int(run["rerun"]), recovered=int(run["recovered"]),
                   first=flag(run["first_success"]), second=flag(run["second_success"]), usd=round(run["usd"], 6))
    for case in cases:
        case.update(run=position[case["run_id"]], job=job_index[case["job_name"]], passed=int(case["passed"]))
    for job_start in starts:
        job_start.update(partial=partial_index[(job_start["run_id"], job_start["run_attempt"])], job=job_index[job_start["job_name"]])
    return {
        "start": start.isoformat(),
        "days": day(max(project["window_end"] for project in projects)) + 1,
        "projects": [{"repository": p["repository"], "name": PROJECTS[p["repository"]], "slug": name(p["repository"]),
                      "first": day(p["window_start"]), "last": day(p["window_end"]), "allJobsRead": p["all_jobs_read"],
                      "sample": SAMPLES.get(p["repository"], "")} for p in projects],
        "dailyRuns": [[index[r["repository"]], day(r["day"]), r["runs"]] for r in rows(db, DAILY_RUNS)],
        "failed": columns(failed, ["project", "day", "in_cost_period", "run_id", "rerun", "recovered", "seconds_to_green",
                                   "started_by", "first", "second", "reruns", "usd", "priced_seconds", "own_seconds"]),
        "jobs": jobs,
        "cases": columns(cases, ["run", "job", "passed"]),
        "partialReruns": [position[r["run_id"]] for r in partials],
        "repeatedJobs": columns(starts, ["partial", "job"]),
        "recommendations": rows(db, "select repository, recommendation, reason from analytics.rerun_recommendations order by all"),
        "numbers": NUMBERS,
    }


def node(data_path, *mode):
    """Run site/app.js in Node.js, the same code that runs in the browser."""
    executable = shutil.which("node")
    if not executable:
        raise SystemExit("Install Node.js 20 or newer to write the browser report.")
    script = ROOT / "scripts/render_site.mjs"
    return subprocess.run([executable, str(script), str(data_path), *mode], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def check(data_path, projects, repeated):
    """Stop if the numbers that the page computes differ from rerun-study.sql, which matches the Power BI report.

    The SQL rounds shares to six decimals and the rest to three, so the check allows half of the last digit.
    """
    computed = {row["repository"]: row for row in json.loads(node(data_path, "numbers"))}
    for project in projects:
        own = computed.get(project["repository"], {})
        jobs = [[r["job_name"], r["repeated_in"], r["partial_reruns"]] for r in repeated if r["repository"] == project["repository"]]
        if own.pop("repeated_jobs", None) != jobs:
            raise ValueError(f"{project['repository']}: the page shows other repeated jobs than the SQL")
        for key, expected in project.items():
            value = own.get(key)
            if expected is None or value is None or isinstance(expected, str):
                same = expected == value
            else:
                digits = 6 if key.startswith(("recovery_", "first_", "second_")) else 3
                same = abs(float(expected) - value) <= 0.5 * 10**-digits + 1e-9
            if not same:
                raise ValueError(f"{project['repository']} {key}: the page shows {value}, the SQL gives {expected}")


def runs_page(project, runs, recovered, minutes_to_green):
    repository = project["repository"]
    title = PROJECTS[repository]
    lines = [[f'<a href="https://github.com/{repository}/actions/runs/{run["run_id"]}">{run["run_id"]}'
              f'<span class="sr">, open on GitHub</span> ↗</a>',
              f"{run['created_at']:%Y-%m-%d %H:%M}", run["started_by"] or "–", number(run["reruns"]),
              "Turned green" if run["recovered"] else "Still failed",
              duration(run["seconds_to_green"] / 60) if run["seconds_to_green"] is not None else "–"]
             for run in runs]
    body = f"""
<section class="hero" aria-labelledby="title">
<p class="crumb"><a href="../index.html#runs">Run evidence</a></p>
<h1 id="title">{escape(title)}</h1>
<p class="subtitle">Every failed pull request run of <a href="https://github.com/{repository}">{repository}</a> that was rerun. Newest first, times in UTC.</p>
{tiles([("Failed runs that were rerun", number(len(runs))), ("Turned green", number(recovered)),
        ("Recovery", f"{recovered / len(runs):.1%}"), ("Time to green", f"{minutes_to_green:,.0f} min")])}
</section>
<section aria-label="Runs">
{table(f"Failed runs of {escape(title)} that were rerun",
       ["Run", "Created", "First rerun by", "Reruns", "Result", "Time to green"], lines, numeric={3, 5})}
<p class="note"><a href="{NUMBERS}{name(repository)}.md">All numbers and recommendations for {escape(title)} ↗</a></p>
</section>
"""
    return page(f"{title} runs · CI reliability", f"Failed CI runs of {title} that were rerun.", body, depth=1, current="runs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="DuckDB database produced by scripts/run_rerun_kpis.py")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        data = export(db)
        projects = rows(db, (ROOT / "powerbi/validation/rerun-study.sql").read_text(encoding="utf-8"))
        runs = rows(db, RUNS)
        repeated = rows(db, TOP_REPEATED_JOBS)

    (SITE / "runs").mkdir(parents=True, exist_ok=True)
    data_path = SITE / "data.json"
    data_path.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    check(data_path, projects, repeated)
    body = node(data_path)
    (SITE / "index.html").write_text(page(
        "Do CI reruns help? · CI reliability",
        "How often a rerun turns a failed CI run green in ten open-source projects, and what it costs.",
        body, script=True), encoding="utf-8", newline="\n")
    for project in projects:
        own = [run for run in runs if run["repository"] == project["repository"]]
        if len(own) != project["rerun_runs"]:
            raise ValueError(f"{project['repository']} lists {len(own)} runs, but the results count {project['rerun_runs']}")
        path = SITE / "runs" / f"{name(project['repository'])}.html"
        path.write_text(runs_page(project, own, project["recovered_runs"], project["minutes_to_green"]),
                        encoding="utf-8", newline="\n")
    print(f"Wrote the browser report with {len(data['failed']['day']):,} failed runs in {len(projects)} projects")


if __name__ == "__main__":
    main()
