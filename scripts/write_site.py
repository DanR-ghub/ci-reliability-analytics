"""Write the browser version of the report: one page with the results and one page of runs for each project."""

import argparse
import re
from html import escape
from pathlib import Path

import duckdb

from export_powerbi import PROJECTS, ROOT
from write_project_pages import duration, rows

SITE = ROOT / "site"
REPOSITORY = "https://github.com/DanR-ghub/ci-reliability-analytics"
NUMBERS = REPOSITORY + "/blob/main/docs/analysis/recommendations/"
SECTIONS = [("results", "Results"), ("cost", "Cost of reruns"), ("random", "Random failures"),
            ("recommendations", "Recommendations"), ("runs", "Run evidence")]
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
TOP_RANDOM_JOB = """
    select repository, job_name as job, failures_run_again as failed, random_failures as passed
    from analytics.rerun_random_failures
    where median_seconds >= 60
    qualify row_number() over (partition by repository order by random_failures desc, job_name) = 1
"""


def number(value):
    return f"{value:,}"


def percent(value, digits=1):
    return f"{value:.{digits}%}"


def wilson(count, total):
    """The same 95% interval as the Recovery Interval measure in Power BI."""
    z = 1.959963984540054
    rate = count / total
    centre = (rate + z**2 / (2 * total)) / (1 + z**2 / total)
    half = z * (rate * (1 - rate) / total + z**2 / (4 * total**2)) ** 0.5 / (1 + z**2 / total)
    return f"{(centre - half) * 100:.0f}–{(centre + half) * 100:.0f}%"


def minutes(value):
    return f"{value:,.0f} min"


def name(repository):
    return repository.split("/")[1]


def page(title, description, body, depth=0):
    up = "../" * depth
    links = "".join(f'<a href="{up}index.html#{anchor}">{label}</a>' for anchor, label in SECTIONS)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="top">
<a class="brand" href="{up}index.html"><span class="mark" aria-hidden="true">CI</span> CI reliability</a>
<nav aria-label="Sections">{links}</nav>
</header>
<main id="main">
{body}
</main>
<footer>
<p>Data from the GitHub Actions API. <a href="{REPOSITORY}">Source code and method on GitHub</a> ·
<a href="{REPOSITORY}/raw/main/powerbi/RerunStudy.pbix">Power BI report</a></p>
</footer>
</body>
</html>
"""


def table(caption, head, body, numeric=None):
    """A table in a region that scrolls sideways on small screens and can be reached with the keyboard.

    numeric lists the columns to align right. By default, all columns but the first.
    """
    numeric = set(range(1, len(head))) if numeric is None else set(numeric)
    align = lambda i: ' class="num"' if i in numeric else ""
    cells = "".join(f'<th scope="col"{align(i)}>{h}</th>' for i, h in enumerate(head))
    lines = [f'<tr><th scope="row">{first}</th>' + "".join(f"<td{align(i)}>{cell}</td>" for i, cell in enumerate(rest, 1))
             + "</tr>" for first, *rest in body]
    key = re.sub(r"[^a-z0-9]+", "-", caption.lower()).strip("-")
    # The title stays outside the region, so it does not scroll away on a phone.
    return (f'<h3 class="table-title" id="{key}">{caption}</h3>'
            f'<div class="scroll" role="region" aria-labelledby="{key}" tabindex="0">'
            f'<table aria-labelledby="{key}"><thead><tr>{cells}</tr></thead>'
            f"<tbody>{''.join(lines)}</tbody></table></div>")


def bars(title, items, series, colors=("s0", "s1"), top=None):
    """Horizontal bars with the value next to each bar. items: (label, [value or None per series], [text per series]).

    Shares use a full bar for 100%, other values the largest value.
    """
    top = top or max((value for _, values, _ in items for value in values if value is not None), default=1)
    legend = "" if len(series) == 1 else (
        '<ul class="legend">' + "".join(f'<li><span class="key {colors[i]}" aria-hidden="true"></span>{label}</li>'
                                        for i, label in enumerate(series)) + "</ul>")
    lines = []
    for label, values, texts in items:
        marks = "".join(
            f'<span class="bar"><span class="fill {colors[i]}" style="width:{100 * value / top:.1f}%" aria-hidden="true" '
            f'title="{escape(label)}: {escape(series[i])} {text}"></span>'
            f'<span class="value"><span class="sr">{escape(series[i])}: </span>{text}</span></span>'
            for i, (value, text) in enumerate(zip(values, texts)) if value is not None)
        lines.append(f'<li><span class="label">{escape(label)}</span><span class="marks">{marks}</span></li>')
    return f'<figure class="chart"><figcaption><h3>{title}</h3>{legend}</figcaption><ul class="bars">{"".join(lines)}</ul></figure>'


def tiles(items):
    return '<dl class="tiles">' + "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in items) + "</dl>"


def home(projects, recommendations, random_jobs):
    by_recovery = sorted(projects, key=lambda p: p["recovered_runs"] / p["rerun_runs"], reverse=True)
    label = {p["repository"]: PROJECTS[p["repository"]] for p in projects}
    total = lambda key: sum(p[key] or 0 for p in projects)

    results = table("Results by project",
                    ["Project", "Failed", "Rerun", "Rerun rate", "Turned green", "Recovery", "95% interval", "Time to green"],
                    [[label[p["repository"]], number(p["failed_runs"]), number(p["rerun_runs"]),
                      percent(p["rerun_runs"] / p["failed_runs"]), number(p["recovered_runs"]),
                      percent(p["recovered_runs"] / p["rerun_runs"]), wilson(p["recovered_runs"], p["rerun_runs"]),
                      minutes(p["minutes_to_green"])] for p in by_recovery])
    recovery = bars("Rerun failures that turned green",
                    [(label[p["repository"]], [p["recovered_runs"] / p["rerun_runs"]],
                      [percent(p["recovered_runs"] / p["rerun_runs"])]) for p in by_recovery], ["Recovery"], top=1)
    second = [p for p in projects if p["first_rerun_success"] is not None]
    second = bars("Does a second rerun help?",
                  [(label[p["repository"]], [p["first_rerun_success"], p["second_rerun_success"]],
                    [percent(p["first_rerun_success"], 0), percent(p["second_rerun_success"], 0)])
                   for p in sorted(second, key=lambda p: p["first_rerun_success"], reverse=True)],
                  ["First rerun succeeded", "Second rerun succeeded"], top=1)
    starters = [p for p in projects if p["recovery_after_person"] is not None]
    starters = bars("Who started the rerun?",
                    [(label[p["repository"]], [p["recovery_after_person"], p["recovery_after_bot"]],
                      [percent(p["recovery_after_person"], 0), percent(p["recovery_after_bot"], 0)])
                     for p in sorted(starters, key=lambda p: p["recovery_after_person"], reverse=True)],
                    ["Green after a person reran it", "Green after a bot reran it"], colors=("s0", "s2"), top=1)

    by_cost = sorted(projects, key=lambda p: p["cost_usd"], reverse=True)
    cost = bars("Estimated cost of reruns, by project",
                [(label[p["repository"]], [p["cost_usd"]], [f"${p['cost_usd']:,.0f}"]) for p in by_cost], ["Estimated cost"])
    costs = table("Cost of reruns by project",
                  ["Project", "Reruns", "Hours at GitHub prices", "Hours on own machines", "Estimated cost", "Per green run"],
                  [[label[p["repository"]], number(p["reruns"]), f"{p['priced_hours']:,.0f}",
                    f"{p['own_machine_hours']:,.0f}" if p["own_machine_hours"] else "–",
                    f"${p['cost_usd']:,.0f}", f"${p['cost_per_green_run']:,.2f}"] for p in by_cost])

    by_random = sorted(projects, key=lambda p: p["random_failures"] / p["job_failures_run_again"], reverse=True)
    random_chart = bars("Job failures that passed on the same commit",
                        [(label[p["repository"]], [p["random_failures"] / p["job_failures_run_again"]],
                          [percent(p["random_failures"] / p["job_failures_run_again"], 0)]) for p in by_random],
                        ["Passed on the same commit"], top=1)
    random_table = table("Random failures by project",
                         ["Project", "Job failures that ran again", "Passed on the same commit", "Share"],
                         [[label[p["repository"]], number(p["job_failures_run_again"]), number(p["random_failures"]),
                           percent(p["random_failures"] / p["job_failures_run_again"], 0)] for p in by_random])
    top_jobs = table("Job with the most random failures in each project",
                     ["Project", "Job", "Failed and ran again", "Then passed"],
                     [[label[p["repository"]], f'<code>{escape(random_jobs[p["repository"]]["job"])}</code>',
                       number(random_jobs[p["repository"]]["failed"]), number(random_jobs[p["repository"]]["passed"])]
                      for p in by_random], numeric=(2, 3))

    advice = []
    for p in sorted(projects, key=lambda p: label[p["repository"]].lower()):
        items = [r for r in recommendations if r["repository"] == p["repository"]]
        text = "".join(f"<li><strong>{escape(r['recommendation'])}.</strong> {escape(r['reason'])}</li>" for r in items)
        advice.append(f'<article class="card"><h3>{escape(label[p["repository"]])}</h3>'
                      + (f"<ul>{text}</ul>" if items else "<p>The data is not enough for a recommendation.</p>")
                      + f'<p class="links"><a href="{NUMBERS}{name(p["repository"])}.md">See numbers<span class="sr"> for '
                        f'{escape(label[p["repository"]])}</span> ↗</a></p></article>')

    evidence = "".join(
        f'<li><a href="runs/{name(p["repository"])}.html">{escape(label[p["repository"]])}</a> '
        f'<span class="muted">{number(p["rerun_runs"])} runs</span></li>'
        for p in sorted(projects, key=lambda p: label[p["repository"]].lower()))

    body = f"""
<section class="hero" aria-labelledby="title">
<h1 id="title">Do CI reruns help?</h1>
<p class="subtitle">Failed pull request runs in ten open-source projects · 56 days per project, 41 weeks for Angular and Netty</p>
{tiles([("Workflow runs", number(total("workflow_runs"))), ("Failed runs", number(total("failed_runs"))),
        ("Failed runs that were rerun", number(total("rerun_runs"))), ("Turned green after a rerun", number(total("recovered_runs")))])}
</section>

<section id="results" aria-labelledby="results-title">
<h2 id="results-title">Results</h2>
<div class="panel">{results}</div>
<div class="grid three">
<div class="panel">{recovery}</div>
<div class="panel">{second}</div>
<div class="panel">{starters}</div>
</div>
<p class="note">Recovery is the share of rerun failures that later turned green. Time to green is the median time from the end of the failed run to the end of the first successful rerun. The second and third charts leave out small groups: under 25 second reruns, under 10 runs rerun by people or by bots, or projects where bots start at least half of the reruns. PyTorch is a random sample of 10,000 of its 31,902 runs.</p>
</section>

<section id="cost" aria-labelledby="cost-title">
<h2 id="cost-title">Cost of reruns</h2>
<p>Job time in 56 days of reruns, at <a href="https://docs.github.com/en/billing/reference/actions-runner-pricing">GitHub list prices</a> from December 3, 2026. The projects may pay less or nothing.</p>
{tiles([("Reruns", number(total("reruns"))), ("Hours at GitHub prices", f"{total('priced_hours'):,.0f}"),
        ("Hours on own machines", f"{total('own_machine_hours'):,.0f}"), ("Estimated cost", f"${total('cost_usd'):,.0f}")])}
<div class="panel">{costs}</div>
<div class="panel narrow">{cost}</div>
<p class="note">Per green run divides the estimated cost by the failed runs that turned green. It is too low for PyTorch, VS Code, and Airflow, which also use their own machines.</p>
</section>

<section id="random" aria-labelledby="random-title">
<h2 id="random-title">Random failures</h2>
<p>A job failed at random if it later passed in a rerun of the same commit. Jobs with a median time under a minute are left out.</p>
<div class="grid">
<div class="panel">{random_chart}</div>
<div class="panel">{random_table}</div>
</div>
<div class="panel">{top_jobs}</div>
</section>

<section id="recommendations" aria-labelledby="advice-title">
<h2 id="advice-title">What should each project do?</h2>
<p>The same rules apply to every project. A recommendation needs at least 25 cases behind it.</p>
<div class="cards">{''.join(advice)}</div>
</section>

<section id="runs" aria-labelledby="runs-title">
<h2 id="runs-title">Run evidence</h2>
<p>Every failed run that was rerun, with a link to the run on GitHub.</p>
<ul class="projects">{evidence}</ul>
</section>
"""
    return page("Do CI reruns help? · CI reliability",
                "How often a rerun turns a failed CI run green in ten open-source projects, and what it costs.", body)


def runs_page(project, runs):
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
{tiles([("Failed runs that were rerun", number(project["rerun_runs"])), ("Turned green", number(project["recovered_runs"])),
        ("Recovery", percent(project["recovered_runs"] / project["rerun_runs"])), ("Time to green", minutes(project["minutes_to_green"]))])}
</section>
<section aria-label="Runs">
{table(f"Failed runs of {escape(title)} that were rerun",
       ["Run", "Created", "First rerun by", "Reruns", "Result", "Time to green"], lines, numeric=(3, 5))}
<p class="note"><a href="{NUMBERS}{name(repository)}.md">All numbers and recommendations for {escape(title)} ↗</a></p>
</section>
"""
    return page(f"{title} runs · CI reliability", f"Failed CI runs of {title} that were rerun.", body, depth=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="DuckDB database produced by scripts/run_rerun_kpis.py")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        projects = rows(db, (ROOT / "powerbi/validation/rerun-study.sql").read_text(encoding="utf-8"))
        recommendations = rows(db, "select * from analytics.rerun_recommendations order by all")
        random_jobs = {row["repository"]: row for row in rows(db, TOP_RANDOM_JOB)}
        runs = rows(db, RUNS)

    (SITE / "runs").mkdir(parents=True, exist_ok=True)
    (SITE / "index.html").write_text(home(projects, recommendations, random_jobs), encoding="utf-8", newline="\n")
    for project in projects:
        own = [run for run in runs if run["repository"] == project["repository"]]
        if len(own) != project["rerun_runs"]:
            raise ValueError(f"{project['repository']} lists {len(own)} runs, but the results count {project['rerun_runs']}")
        path = SITE / "runs" / f"{name(project['repository'])}.html"
        path.write_text(runs_page(project, own), encoding="utf-8", newline="\n")
    print(f"Wrote the browser report with {len(runs):,} runs in {len(projects)} projects")


if __name__ == "__main__":
    main()
