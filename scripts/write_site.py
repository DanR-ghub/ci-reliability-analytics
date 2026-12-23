"""Write the browser version of the report.

The script reads the report tables from data/gold, the same CSV files as the Power BI report, and writes
one row for each failed run to site/data.json. site/app.js turns these rows into the report,
both in the browser, where the filters work, and here, through Node.js, for the first view of index.html.
It also writes one page of runs for each project, the full write-up, and the numbers in the README and in the study
results, which come from the same fields as the write-up.
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from datetime import datetime
from html import escape
from pathlib import Path

import duckdb

import write_study
from export_report_data import GOLD
from write_project_pages import ROOT, duration, rows

SITE = ROOT / "site"
# A draft of the site, with the sections of the write-up that still wait for data. GitHub Pages publishes the whole
# site folder, so the draft stays outside it.
DRAFT = ROOT / "data/local/site-draft"
REPOSITORY = "https://github.com/DanR-ghub/ci-reliability-analytics"
ADDRESS = "https://danr-ghub.github.io/ci-reliability-analytics/"
# The same holder as in LICENSE, on every page, so that a copy of a page still names its author.
RIGHTS = "© 2026 Danylo Rohoza (DanR-ghub). All rights reserved."
# The words of the page around the content. The report is in English, and the write-up also in Polish.
UI = {
    "en": {"skip": "Skip to the content", "contents": "Contents", "pages": "Pages", "theme": "Dark theme",
           "data": "Data from the GitHub Actions API.", "code": "Source code and method on GitHub",
           "pbix": "Power BI report", "rights": RIGHTS, "reuse": "Reuse needs my written permission",
           "notice": "rights notice"},
    "pl": {"skip": "Przejdź do treści", "contents": "Spis treści", "pages": "Menu", "theme": "Ciemny motyw",
           "data": "Dane z GitHub Actions API.", "code": "Kod źródłowy i metoda na GitHubie",
           "pbix": "Raport Power BI", "rights": "© 2026 Danylo Rohoza (DanR-ghub). Wszelkie prawa zastrzeżone.",
           "reuse": "Ponowne użycie wymaga mojej pisemnej zgody", "notice": "informacja o prawach"},
}
# The write-up in each language: where it is, its name next to the brand in the header, the link back to the report,
# and the switch to the other language.
STUDY_PAGES = {
    "en": {"path": "study.html", "depth": 0, "name": "Full study", "back": "The report",
           "title": "Do CI reruns help? The full study · CI reliability",
           "description": "How often a rerun turns a failed CI run green in ten open-source projects, how I found out, "
                          "and the errors I found in my own data.",
           "switch": ("pl", "PL", "Przeczytaj po polsku")},
    "pl": {"path": "pl/study.html", "depth": 1, "name": "Pełne badanie", "back": "Raport",
           "back_title": "Raport z liczbami (po angielsku)",
           "title": "Czy ponowne uruchamianie CI pomaga? Pełne badanie · CI reliability",
           "description": "Jak często ponowienie zmienia nieudany przebieg CI w zielony w dziesięciu projektach open "
                          "source, jak to sprawdziłem i jakie błędy znalazłem we własnych danych.",
           "switch": ("en", "EN", "Read it in English")},
}
# The picture a shared link shows. scripts/print_study.mjs draws it from the first figure of the write-up.
PREVIEW_ALT = "Share of the failed CI runs that turned green after a rerun, in each of ten open-source projects"
NUMBERS = REPOSITORY + "/blob/main/docs/analysis/recommendations/"
SECTIONS = [("results", "Results"), ("cost", "Cost of reruns"), ("trend", "Over time"), ("random", "Random failures"),
            ("recommendations", "Recommendations"), ("runs", "Run evidence")]
# A small icon for each page in the side menu.
PAGE_ICONS = {
    "results": '<path d="M4 20h16M7 16v-5M12 16V6M17 16v-8"/>',
    "cost": '<circle cx="12" cy="12" r="9"/><path d="M14.8 9.2A3 3 0 0 0 12 8c-1.7 0-2.8.9-2.8 2s1.1 1.6 2.8 2 2.8.9 2.8 2-1.1 2-2.8 2a3 3 0 0 1-2.8-1.2M12 6v2M12 16v2"/>',
    "trend": '<path d="M4 4v16h16M7 15l4-4 3 3 5-6"/>',
    "random": '<path d="M16 4h4v4M4 20 20 4M20 16v4h-4M15 15l5 5M4 4l5 5"/>',
    "recommendations": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
    "runs": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
    "study": '<path d="M4 19V5a2 2 0 0 1 2-2h14v14H6a2 2 0 0 0-2 2zm0 0a2 2 0 0 0 2 2h14M8 7h8M8 11h6"/>',
}
# The sections of the write-up in its contents, each with an icon and a name short enough for one line, like the
# pages of the report. The headings keep their full names.
STUDY_SECTIONS = {
    "summary": ('<path d="M4 6h16M4 12h10M4 18h13"/>', "Summary", "Podsumowanie"),
    "question": ('<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7M12 17h.01"/>',
                 "The question", "Pytanie"),
    "road": ('<path d="M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 7v5l3 2"/>', "Background", "Geneza"),
    "data": ('<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
             "Data", "Dane"),
    "method": ('<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3M7.5 15h9"/>', "Method", "Metoda"),
    "results": (PAGE_ICONS["results"], "Results", "Wyniki"),
    "errors": ('<path d="M12 3 2 20h20L12 3zM12 10v4M12 17h.01"/>', "Errors in my data", "Błędy w danych"),
    "learned": ('<path d="M22 9 12 4 2 9l10 5 10-5zM6 11v5c3 2 9 2 12 0v-5M22 9v6"/>', "What I learned",
                "Czego się nauczyłem"),
    "recommendations": (PAGE_ICONS["recommendations"], "Recommendations", "Rekomendacje"),
    "limits": ('<circle cx="12" cy="12" r="9"/><path d="M5.6 5.6l12.8 12.8"/>', "Limits", "Ograniczenia"),
    "next": ('<circle cx="12" cy="12" r="9"/><path d="M8 12h8M13 8l4 4-4 4"/>', "What comes next", "Co dalej"),
    "appendix": ('<path d="M4 17l6-5-6-5M12 19h8"/>', "Appendix", "Dodatek"),
}
# The way back from the write-up to the report.
REPORT_ICON = ('<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/>'
               '<rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>')
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' "
        "rx='6' fill='%23205063'/%3E%3Ctext x='16' y='21' font-family='Segoe UI,sans-serif' font-size='13' font-weight='600' "
        "fill='white' text-anchor='middle'%3ECI%3C/text%3E%3C/svg%3E")

# The site reads the report tables from data/gold, the same CSV files as the Power BI report.
PROJECT_ROWS = """
    select repository, project, first_day as window_start, last_day as window_end, cost_month, has_cost_month,
        all_jobs_read, listed_runs, runs_on_github, recovery_times_fewer_runs
    from report_projects
    order by repository
"""
# All runs by day, for the number of workflow runs.
DAILY_RUNS = "select repository, day, runs from report_daily_runs order by all"
# The intervals of the recovery, straight from the database, to check the ones that the page computes.
INTERVALS = "select repository, low, high from analytics.rerun_rate_intervals where share = 'recovery'"
# One row for each failed run. Costs, hours, and reruns count only in the last complete month of each project.
FAILED_RUNS = """
    select repository, run_id, created_at::date as day, in_cost_period, rerun, recovered, seconds_to_green,
        case started_by when 'Bot' then 'B' when 'Person' then 'P' else '' end as started_by,
        first_rerun_succeeded as first_success, second_rerun_succeeded as second_success, reruns,
        usd::double as usd, priced_seconds, own_seconds
    from report_failed_runs
    order by repository, created_at, run_id
"""
RANDOM_CASES = "select run_id, job as job_name, passed from report_random_failure_cases order by run_id, job_name"
PARTIAL_RERUNS = "select run_id, run_attempt from report_partial_reruns order by run_id, run_attempt"
REPEATED_JOB_STARTS = """
    select run_id, run_attempt, job as job_name
    from report_repeated_job_starts
    order by run_id, run_attempt, job_name
"""
# The ten jobs of each project that the Power BI report can show.
TOP_REPEATED_JOBS = """
    select repository, job as job_name, reruns_with_job as repeated_in, partial_reruns
    from report_repeated_jobs
    where partial_reruns >= 100
    order by repository, repeated_in desc, job_name
"""
RUNS = """
    select repository, run_id, created_at, recovered, seconds_to_green, started_by, reruns
    from report_failed_runs
    where rerun
    order by repository, created_at desc, run_id
"""
RECOMMENDATIONS = "select repository, recommendation, reason from report_recommendations order by repository, priority"
# Why jobs failed at random in the last four weeks, and the tests that failed most often, as in Power BI.
FAILURE_CAUSES = "select repository, position, failures from report_failure_causes order by repository, position"
FAILING_TESTS = """
    select repository, test, failed_runs, pull_requests, last_day
    from report_failing_tests
    where rank <= 10
    order by repository, rank
"""
# Why the trend of a project changed.
TREND_NOTES = "select repository, day, month, note, link from report_trend_notes order by repository, day"


def read_report_tables(db, folder):
    """Make each CSV file of the report tables readable as a view with the same name."""
    for path in sorted(folder.glob("report_*.csv")):
        db.execute(f"create view {path.stem} as select * from read_csv('{path.as_posix()}', header = true)")


def number(value):
    return f"{value:,}"


def sample(project):
    """Describe a project whose data is a random sample of its runs, or return nothing."""
    if project["runs_on_github"] <= project["listed_runs"]:
        return ""
    first, last = (datetime.fromisoformat(str(project[key])) for key in ("window_start", "window_end"))
    return (f"{project['project']} is a random sample of {project['listed_runs']:,} of its {project['runs_on_github']:,} runs "
            f"from {first:%b} {first.day} to {last:%b} {last.day}, and is not updated.")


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


def page(title, description, body, depth=0, script=False, current="", nav=None, path="", study=False, language="en"):
    """A page of the site. nav replaces the menu of report pages, and path is the address of the page in the site.

    study adds a link to the write-up below the menu. It is set only when the write-up is written, so the published
    site never links to a page that is not there. language sets the words around the content, and on the write-up
    it adds the switch to the same page in the other language.
    """
    up = "../" * depth
    ui = UI[language]
    mark = lambda anchor: ' aria-current="page"' if anchor == current else ""
    # On the report itself the links only change the page, so they keep the address of the page it was opened at.
    links = nav or "".join(f'<a href="{up + "index.html" if depth else ""}#{anchor}" data-page="{anchor}"{mark(anchor)}>'
                           f'<svg viewBox="0 0 24 24" aria-hidden="true">{PAGE_ICONS[anchor]}</svg>{label}</a>'
                           for anchor, label in SECTIONS)
    if study and not nav:
        links += (f'<a class="study-link" href="{up}study.html"><svg viewBox="0 0 24 24" aria-hidden="true">'
                  f'{PAGE_ICONS["study"]}</svg>The full study</a>')
    url = ADDRESS + (path or ("" if not depth else "runs/"))
    alternates = switch = name = ""
    if nav:
        name = f'<span class="section"><span aria-hidden="true">·</span> {STUDY_PAGES[language]["name"]}</span>\n'
        alternates = "".join(f'<link rel="alternate" hreflang="{code}" href="{ADDRESS}{other["path"]}">\n'
                             for code, other in STUDY_PAGES.items())
        alternates += f'<link rel="alternate" hreflang="x-default" href="{ADDRESS}{STUDY_PAGES["en"]["path"]}">\n'
        code, short, label = STUDY_PAGES[language]["switch"]
        switch = (f'<a class="lang" href="{up}{STUDY_PAGES[code]["path"]}" hreflang="{code}" lang="{code}" '
                  f'title="{label}"><span aria-hidden="true">{short}</span><span class="sr">{label}</span></a>\n')
    # The report runs app.js, and the write-up runs study.js, which marks the section being read in its contents.
    scripts = (f'<script type="module" src="app.js?v={version(SITE / "app.js")}"></script>' if script else
               f'<script src="{up}study.js?v={version(SITE / "study.js")}" defer></script>' if nav else "")
    return f"""<!DOCTYPE html>
<html lang="{language}" data-theme="dark" data-version="{version(SITE / 'data.json')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ADDRESS}preview.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{PREVIEW_ALT}">
<meta name="twitter:card" content="summary_large_image">
{alternates}<link rel="icon" href="{ICON}">
<link rel="stylesheet" href="{up}style.css?v={version(SITE / 'style.css')}">
<script src="{up}header.js?v={version(SITE / 'header.js')}"></script>
{scripts}
</head>
<body>
<a class="skip" href="#main">{ui["skip"]}</a>
<header class="top">
<a class="brand" href="{up}index.html"><span class="mark" aria-hidden="true">CI</span> CI reliability</a>
{name}{switch}{THEME_BUTTON.replace("Dark theme", ui["theme"])}
{MENU_BUTTON.replace(">Pages<", ">" + ui["pages"] + "<")}
</header>
<div class="layout{' study' if nav else ''}">
<nav class="side{' toc' if nav else ''}" id="pages" aria-label="{ui['contents'] if nav else ui['pages']}">{links}</nav>
<main id="main">
{body}
</main>
</div>
<footer>
<p>{ui["data"]} <a href="{REPOSITORY}">{ui["code"]}</a> ·
<a href="{REPOSITORY}/raw/main/powerbi/RerunStudy.pbix">{ui["pbix"]}</a></p>
<p class="rights">{ui["rights"]} {ui["reuse"]} (<a href="{REPOSITORY}/blob/main/LICENSE">{ui["notice"]}</a>).</p>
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


def steps(values):
    """Store each number as its difference from the one before. Run IDs and row numbers in order then become small
    numbers that repeat, which compress to less than half. unpack() in app.js adds them up again."""
    return [value - before for before, value in zip([0, *values], values)]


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
        run.update(project=index[run["repository"]], day=day(run["day"]),
                   in_cost_period=int(run["in_cost_period"]), rerun=int(run["rerun"]), recovered=int(run["recovered"]),
                   first=flag(run["first_success"]), second=flag(run["second_success"]), usd=round(run["usd"], 6))
    for case in cases:
        case.update(run=position[case["run_id"]], job=job_index[case["job_name"]], passed=int(case["passed"]))
    for job_start in starts:
        job_start.update(partial=partial_index[(job_start["run_id"], job_start["run_attempt"])], job=job_index[job_start["job_name"]])
    return {
        "start": start.isoformat(),
        "days": day(max(project["window_end"] for project in projects)) + 1,
        "costMonth": f"{projects[0]['cost_month']:%B %Y}",
        "projects": [{"repository": p["repository"], "name": p["project"], "slug": name(p["repository"]),
                      "first": day(p["window_start"]), "last": day(p["window_end"]), "allJobsRead": p["all_jobs_read"],
                      "hasCostMonth": p["has_cost_month"], "fewerRuns": p["recovery_times_fewer_runs"], "sample": sample(p)}
                     for p in projects],
        "dailyRuns": [[index[r["repository"]], day(r["day"]), r["runs"]] for r in rows(db, DAILY_RUNS)],
        "failed": {**columns(failed, ["project", "day", "in_cost_period", "rerun", "recovered", "seconds_to_green",
                                      "started_by", "first", "second", "reruns", "usd", "priced_seconds", "own_seconds"]),
                   # Only the runs that were rerun need their ID, for the links to GitHub.
                   "rerun_ids": steps([run["run_id"] for run in failed if run["rerun"]])},
        "jobs": jobs,
        "cases": {**columns(cases, ["job", "passed"]), "run": steps([case["run"] for case in cases])},
        "partialReruns": steps([position[r["run_id"]] for r in partials]),
        "repeatedJobs": {"partial": steps([job_start["partial"] for job_start in starts]),
                         "job": [job_start["job"] for job_start in starts]},
        "recommendations": rows(db, RECOMMENDATIONS),
        # [project, cause, failures], with the causes in the order of report_failure_causes: Test, Download or other
        # server, Lost machine, Time limit, Unknown, No log.
        "causes": [[index[r["repository"]], r["position"] - 1, r["failures"]] for r in rows(db, FAILURE_CAUSES)],
        # [project, test, failed runs, pull requests, day of the last failure]
        "failingTests": [[index[r["repository"]], r["test"], r["failed_runs"], r["pull_requests"], day(r["last_day"])]
                         for r in rows(db, FAILING_TESTS)],
        "notes": [{"project": index[n["repository"]], "day": day(n["day"]), "month": f"{n['month']:%Y-%m}", "note": n["note"],
                   "link": n["link"]} for n in rows(db, TREND_NOTES)],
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


def check(data_path, projects, repeated, intervals):
    """Stop if the numbers that the page computes differ from rerun-study.sql, which matches the Power BI report.

    The SQL rounds shares to six decimals and the rest to three, so the check allows half of the last digit.
    """
    computed = {row["repository"]: row for row in json.loads(node(data_path, "numbers"))}
    for project in projects:
        own = computed.get(project["repository"], {})
        jobs = [[r["job_name"], r["repeated_in"], r["partial_reruns"]] for r in repeated if r["repository"] == project["repository"]]
        if own.pop("repeated_jobs", None) != jobs:
            raise ValueError(f"{project['repository']}: the page shows other repeated jobs than the SQL")
        interval = own.pop("recovery_interval", (0, 0))
        if any(abs(value - expected) > 1e-4 for value, expected in zip(interval, intervals[project["repository"]])):
            raise ValueError(f"{project['repository']}: the page shows the interval {interval}, the SQL gives "
                             f"{intervals[project['repository']]}")
        for key, expected in project.items():
            value = own.get(key)
            if expected is None or value is None or isinstance(expected, str):
                same = expected == value
            else:
                digits = 6 if key.startswith(("recovery_", "first_", "second_")) else 3
                same = abs(float(expected) - value) <= 0.5 * 10**-digits + 1e-9
            if not same:
                raise ValueError(f"{project['repository']} {key}: the page shows {value}, the SQL gives {expected}")


def check_months(data_path, expected):
    """Stop if the trend that the page computes differs from rerun-trend.sql, which matches the Power BI report."""
    computed = json.loads(node(data_path, "months"))
    if [(row["repository"], row["month"]) for row in computed] != [(row["repository"], row["month"]) for row in expected]:
        raise ValueError("The page shows other months than rerun-trend.sql")
    for own, row in zip(computed, expected):
        for key, value in row.items():
            mine = own[key]
            if value is None or mine is None or isinstance(value, str):
                same = value == mine
            else:
                digits = 6 if key in ("rerun_rate", "recovery") else 2 if key == "own_hours" else 3
                same = abs(float(value) - mine) <= 0.5 * 10**-digits + 1e-9
            if not same:
                raise ValueError(f"{row['repository']} {row['month']} {key}: the page shows {mine}, the SQL gives {value}")


def runs_page(project, title, runs, recovered, minutes_to_green, study=False):
    repository = project["repository"]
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
    return page(f"{title} runs · CI reliability", f"Failed CI runs of {title} that were rerun.", body, depth=1, current="runs",
                study=study)


def study_page(body, language="en"):
    """The write-up, with its sections in the menu instead of the pages of the report."""
    info = STUDY_PAGES[language]
    up = "../" * info["depth"]
    # The contents look like the menu of the report, and the way back to the report stands where the report has the
    # link to the write-up: at the bottom.
    toc = ""
    for anchor, _ in write_study.contents(body):
        if anchor not in STUDY_SECTIONS:
            raise ValueError(f"The section {anchor} of the write-up has no icon and short name in STUDY_SECTIONS")
        icon, *names = STUDY_SECTIONS[anchor]
        toc += (f'<a href="#{anchor}"><svg viewBox="0 0 24 24" aria-hidden="true">{icon}</svg>'
                f'{names[write_study.LANGUAGES.index(language)]}</a>')
    title = f' hreflang="en" title="{info["back_title"]}"' if "back_title" in info else ""
    toc += (f'<a class="study-link" href="{up}index.html"{title}><svg viewBox="0 0 24 24" aria-hidden="true">'
            f'{REPORT_ICON}</svg>{info["back"]}</a>')
    return page(info["title"], info["description"], f'<article class="paper">{body}</article>', depth=info["depth"],
                nav=toc, path=info["path"], language=language)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path,
                        help="DuckDB database produced by scripts/run_rerun_kpis.py, for the check against rerun-study.sql")
    parser.add_argument("--data", type=Path, default=GOLD, help="Folder of the report tables as CSV files")
    parser.add_argument("--draft", action="store_true",
                        help=f"Write the site to {DRAFT.relative_to(ROOT).as_posix()}, also with sections of the write-up "
                             "that still wait for data")
    args = parser.parse_args()
    with duckdb.connect() as db:
        db.execute("set timezone = 'UTC'")
        read_report_tables(db, args.data)
        data = export(db)
        runs = rows(db, RUNS)
        repeated = rows(db, TOP_REPEATED_JOBS)
        names = dict(db.execute("select repository, project from report_projects").fetchall())
    # The check compares the page with SQL on the database, which does not go through the CSV files.
    with duckdb.connect(str(args.database), read_only=True) as db, duckdb.connect() as gold:
        db.execute("set timezone = 'UTC'")
        projects = rows(db, (ROOT / "powerbi/validation/rerun-study.sql").read_text(encoding="utf-8"))
        trend = rows(db, (ROOT / "powerbi/validation/rerun-trend.sql").read_text(encoding="utf-8"))
        intervals = {repository: bounds for repository, *bounds in db.execute(INTERVALS).fetchall()}
        gold.execute("set timezone = 'UTC'")
        read_report_tables(gold, args.data)
        study, pending, fields = write_study.build(gold, db, projects)
    # The published site gets the write-up only when no section waits for data. Until then the build leaves it out,
    # so the weekly refresh and the check in CI keep working, and --draft shows the whole text outside site/.
    write_up = args.draft or not pending

    out = DRAFT if args.draft else SITE
    if args.draft:
        shutil.copytree(SITE, out, dirs_exist_ok=True)
    (out / "runs").mkdir(parents=True, exist_ok=True)
    data_path = out / "data.json"
    data_path.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    check(data_path, projects, repeated, intervals)
    check_months(data_path, trend)
    # The main findings stand under the title of the report, above the box about Power BI.
    body = node(data_path)
    if body.count('<aside class="about">') != 1:
        raise ValueError("The report has no single box about Power BI to put the main findings above")
    body = body.replace('<aside class="about">', write_study.summary(fields, write_up) + '<aside class="about">')
    (out / "index.html").write_text(page(
        "Do CI reruns help? · CI reliability",
        "How often a rerun turns a failed CI run green in ten open-source projects, and what it costs.",
        body, script=True, study=write_up), encoding="utf-8", newline="\n")
    for project in projects:
        own = [run for run in runs if run["repository"] == project["repository"]]
        if len(own) != project["rerun_runs"]:
            raise ValueError(f"{project['repository']} lists {len(own)} runs, but the results count {project['rerun_runs']}")
        path = out / "runs" / f"{name(project['repository'])}.html"
        path.write_text(runs_page(project, names[project["repository"]], own, project["recovered_runs"],
                                  project["minutes_to_green"], study=write_up),
                        encoding="utf-8", newline="\n")
    if write_up:
        for language, info in STUDY_PAGES.items():
            target = out / info["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(study_page(study[language], language), encoding="utf-8", newline="\n")
    else:
        print("Left out the write-up, because a section of it waits for data. See it with --draft.")
    if not args.draft:
        write_study.write_documents(fields, ROOT)
    print(f"Wrote the browser report with {len(data['failed']['day']):,} failed runs in {len(projects)} projects"
          + (f" to {out}" if args.draft else ""))


if __name__ == "__main__":
    main()
