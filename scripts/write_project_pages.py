"""Write one page with the recommendations and all numbers of each project, and the table that links them."""

import argparse
import csv
import re
from datetime import timedelta
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
# The names of the projects in the reports, from the dbt seed that the report tables use too.
with (ROOT / "dbt/seeds/projects.csv").open(encoding="utf-8", newline="") as file:
    PROJECTS = {row["repository"]: row["project"] for row in csv.DictReader(file)}

RESULTS = ROOT / "docs/analysis/rerun-study-results.md"
PAGES = ROOT / "docs/analysis/recommendations"
# Why a project whose data is a sample is not updated every week.
NOT_UPDATED = {"pytorch/pytorch": "PyTorch is not updated every week, because GitHub lists none of its runs for some weeks."}
NOTES = {
    "microsoft/vscode": "The job that fails at random most often changes from month to month. From June to November, "
                        "five different jobs came first. At the end of October the project split its Electron smoke "
                        "tests into shards, and `Windows / Electron` and `macOS / Electron` last appear in the data "
                        "on November 3 and 10. In the original window from September 28, `Compile & Hygiene` came first. In 11 of the 16 of its "
                        "failures that I read, the system killed a process, which usually means that the machine ran "
                        "out of memory.",
    "python/cpython": "Since late November 2026, `macOS / build and test (macos-26-intel)` has failed at random mostly "
                      "because its machine lost the connection to GitHub, not because of a test. Of its 14 failures "
                      "that were rerun in the four weeks to December 20, only the first four came from a test. The "
                      "other 10 ended after 45 to 57 minutes with a note that the connection was lost, and left "
                      "[no log](../rerun-study-protocol.md#why-jobs-fail-at-random). GitHub says that a job can cause "
                      "this itself, for example if it uses up the processor or the memory, so I do not know whether the "
                      "job or the machine is to blame. On December 19, the project "
                      "[made the setup of this job faster](https://github.com/python/cpython/pull/164006), because the "
                      "job often ran out of time. But from December 21 to 28, at least 18 runs that already had this "
                      "change lost the connection in the same way. A member of the project also wrote that "
                      "[the Intel Macs will go away soon](https://github.com/python/cpython/pull/164329).",
}
UNCLEAR_COST = {"apache/airflow"}
DETAILS = """
    select
        k.repository, k.window_start, k.window_end, p.cost_month, p.has_cost_month, p.listed_runs, p.runs_on_github,
        s.first_reruns, s.first_successes, s.second_reruns, s.second_successes,
        b.people, b.people_recovered, b.bots, b.bots_recovered,
        t.*, a.*
    from analytics.rerun_workflow_kpis as k
    join report.report_projects as p using (repository)
    join (
        select repository,
            sum(reruns) filter (where rerun_number = 1) as first_reruns,
            sum(successful_reruns) filter (where rerun_number = 1) as first_successes,
            sum(reruns) filter (where rerun_number = 2) as second_reruns,
            sum(successful_reruns) filter (where rerun_number = 2) as second_successes
        from analytics.rerun_success_by_number group by repository
    ) as s using (repository)
    join (
        select repository,
            sum(rerun_runs) filter (where started_by = 'person') as people,
            sum(recovered_runs) filter (where started_by = 'person') as people_recovered,
            sum(rerun_runs) filter (where started_by = 'bot') as bots,
            sum(recovered_runs) filter (where started_by = 'bot') as bots_recovered
        from analytics.rerun_recovery_by_starter group by repository
    ) as b using (repository)
    join (
        select repository as timed,
            quantile_cont(seconds_to_green, 0.25) as quick, quantile_cont(seconds_to_green, 0.75) as slow,
            median(seconds_before_successful_rerun) as waited,
            median(seconds_to_green - seconds_before_successful_rerun) as ran
        from analytics.rerun_recovery_times group by repository
    ) as t on t.timed = k.repository
    left join (
        select repository as estimated, any_value(sooner_runs / weeks) as sooner, any_value(median_seconds_saved) as saved,
            any_value(extra_job_hours / weeks) as extra_hours, any_value(extra_usd / weeks) as extra_usd,
            max(extra_usd / (sooner_runs + extra_green_runs)) as never_pass,
            median(extra_usd / (sooner_runs + extra_green_runs)) as pass_half_as_often,
            min(extra_usd / (sooner_runs + extra_green_runs)) as pass_as_often
        from analytics.rerun_automatic_reruns group by repository
    ) as a on a.estimated = k.repository
"""
REPEATED_JOBS = """
    select job_name, repeated_in, partial_reruns
    from analytics.rerun_repeated_jobs
    where repository = ? and median_seconds >= 60
    order by repeated_in desc, job_name
    limit 10
"""
RANDOM_JOBS = """
    select job_name, failures_run_again, random_failures
    from analytics.rerun_random_failures
    where repository = ? and median_seconds >= 60 and random_failures > 0
    order by random_failures desc, job_name
    limit 10
"""


def rows(db, query, parameters=()):
    cursor = db.execute(query, parameters)
    names = [column[0] for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def part(count, total):
    """Give a percentage only if the group is large enough."""
    return f"{count or 0:,} of {total or 0:,}" + (f" ({count / total:.1%})" if total and total >= 25 else "")


def usd(value):
    return f"${value:,.0f}" if value >= 10 else f"${value:.2f}"


def duration(minutes):
    if minutes < 1:
        return "under 1 min"
    return f"{minutes:.0f} min" if minutes < 60 else f"{minutes / 60:.1f} h"


def with_interval(count, total, interval):
    """Add the 95% interval of the share from rerun_rate_intervals if the group is large enough."""
    if not total or total < 25:
        return part(count, total)
    if (interval["successes"], interval["runs"]) != (count, total):
        raise ValueError(f"The interval is for {interval['successes']} of {interval['runs']}, but the page shows {count} of {total}")
    return f"{count:,} of {total:,} ({count / total:.1%}, {100 * interval['low']:.1f}–{interval['high']:.1%})"


def table(head, body):
    lines = [head, ["---"] + ["---:"] * (len(head) - 1), *body]
    return "\n".join("| " + " | ".join(str(cell) for cell in line) + " |" for line in lines)


def code(text):
    return "`" + text.replace("|", "\\|") + "`"


def advice(text):
    """Show the job names in a recommendation as code. Several jobs are separated by semicolons."""
    action, colon, jobs = text.partition(": ")
    return f"{action}: " + ", ".join(code(job) for job in jobs.split("; ")) if colon else text


def times(count):
    return "once" if count == 1 else f"{count} times"


def stopped(job, start, end):
    """Say why a job with many random failures gets no recommendation. start and end are those of the data."""
    last = job["last_random_failure"]
    recent = job["recent_random_failures"]
    # The job would get a recommendation if the failures of stopped tests counted.
    if recent >= min(25, job["random_failures"] / 2 * 28 / (end - start).days):
        return (f"{code(job['job_group'])} failed at random {times(job['random_failures'])}, {recent:,} of them in the last four "
                f"weeks of the data, the last time on {last:%B} {last.day}. But in {recent - job['recent_without_stopped_tests']:,} of these "
                f"{recent:,}, the logs name only tests that have [stopped failing](../rerun-study-protocol.md#recommendations), "
                "so I give no recommendation for it.")
    text = (f"{code(job['job_group'])} failed at random {times(job['random_failures'])}, but "
            + (f"only {times(recent)}" if recent else "not once") + " in the last four weeks of the data")
    if last >= end - timedelta(days=14):
        return (f"{text}, less than half as often as usual, so I give no recommendation for it. It last failed at random "
                f"on {last:%B} {last.day}.")
    return (f"{text}, the last time on {last:%B} {last.day}. It may be fixed, renamed, or removed, so I give no "
            "recommendation for it.")


def stopped_tests(tests):
    """Say why tests that failed at random often in the last four weeks get no recommendation."""
    return [
        "I give no recommendation for tests that failed at random often in the last four weeks of the data, but not in the last "
        "week. They may be fixed, renamed, removed, or only quiet for now. Their failures also do not count when I choose a "
        "job to fix or to start with.",
        table(["Test", "Failed runs", "Pull requests", "Last failed"],
              [[code(test["test"]), test["failed_runs"], test["pull_requests"],
                f"{test['last_failure']:%B} {test['last_failure'].day}"] for test in tests]),
    ] if tests else []


def fixed_tests(project, tests):
    """Say why tests that the project has fixed get no recommendation."""
    return [
        f"These tests failed at random in the last four weeks of the data, but {project} has fixed them since, so I do not "
        "recommend them. Their failures also do not count when I choose a job to fix or to start with.",
        table(["Test", "Fixed", "Last failed"],
              [[code(test["test"]), f"[{test['fixed_at']:%B} {test['fixed_at'].day}]({test['link']})",
                f"{test['last_failure']:%B} {test['last_failure'].day}"] for test in tests]),
    ] if tests else []


def not_confirmed(recommendations, comparison):
    """Say if the difference behind the advice on second reruns can also be chance."""
    if not comparison or comparison["holds"] or not any(
            item["recommendation"] == "Check the failure before a second rerun" for item in recommendations):
        return []
    return ["The second rerun succeeds less often than the first, and their 95% intervals do not overlap, so the rule gives "
            "the advice. But the difference can also be chance: with the runs up to December 13, 2026, it was not confirmed after "
            f"an [adjustment for many comparisons](../rerun-study-protocol.md#many-comparisons) (p = {comparison['adjusted_p_value']:.3f})."]


def page(project, details, recommendations, stopped_jobs, quiet_tests, fixed, repeated_jobs, random_jobs, intervals,
         comparison):
    repository = project["repository"]
    failed, rerun, green = project["failed_runs"], project["rerun_runs"], project["recovered_runs"]
    first, last = details["window_start"], details["window_end"] - timedelta(days=1)
    parts = [
        f"# {PROJECTS[repository]}",
        f"Pull request runs of [{repository}](https://github.com/{repository}) from {first:%B} {first.day} to "
        f"{last:%B} {last.day}, {last.year}.",
        *([f"The numbers cover a random sample of {details['listed_runs']:,} of the {details['runs_on_github']:,} runs. "
           + NOT_UPDATED.get(repository, "")] if details["runs_on_github"] > details["listed_runs"] else []),
        "## What to do",
        "\n".join(f"- **{advice(item['recommendation'])}.** {item['reason']}" for item in recommendations)
        or "No rule gives a recommendation for this project.",
        *not_confirmed(recommendations, comparison),
        *[stopped(job, details["window_start"], details["window_end"]) for job in stopped_jobs],
        *stopped_tests(quiet_tests),
        *fixed_tests(PROJECTS[repository], fixed),
        *([NOTES[repository]] if repository in NOTES else []),
        "## Do reruns help?",
        table(["Measure", "Result"], [
            ["Workflow runs", f"{project['workflow_runs']:,}"],
            ["Failed runs", f"{failed:,}"],
            ["Failed runs that were rerun", part(rerun, failed)],
            ["Turned green after a rerun", with_interval(green, rerun, intervals["recovery"])],
            ["First rerun succeeded", with_interval(details["first_successes"], details["first_reruns"],
                                                     intervals["first rerun"])],
            ["Second rerun succeeded", with_interval(details["second_successes"], details["second_reruns"],
                                                      intervals.get("second rerun"))],
            ["Green after a person reran it", part(details["people_recovered"], details["people"])],
            *([["Green after a bot reran it", part(details["bots_recovered"], details["bots"])]] if details["bots"] else []),
            ["Typical time to green", duration(project["minutes_to_green"])],
            ["Middle half of runs", f"{duration(details['quick'] / 60)} – {duration(details['slow'] / 60)}"],
            ["Typical wait before the successful rerun", duration(details["waited"] / 60)],
            ["Typical length of that rerun", duration(details["ran"] / 60)],
        ]),
        "The ranges are 95% intervals. They are wider where runs of the same week often fail together "
        "([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).",
        "## What do reruns cost?",
        *([f"These are list prices for {details['cost_month']:%B %Y}, the last complete month of the data, and not what "
           "the project paid.",
           table(["Measure", "Result"], [
               ["Reruns", f"{project['reruns']:,}"],
               ["Job hours at GitHub prices", f"{project['priced_hours']:,.0f}"],
               ["Job hours on the project's own machines", f"{project['own_machine_hours'] or 0:,.0f}"],
               ["Estimated cost", usd(project["cost_usd"])],
               ["Cost per run that turned green", usd(project["cost_per_green_run"])],
           ])] if details["has_cost_month"] else
          [f"The costs cover {details['cost_month']:%B %Y}, the last complete month of the data, in every project. The "
           f"data of this project ends on {last:%B} {last.day}, so it has no costs."]),
        "## Which jobs start again most often?",
        table(["Job", "Partial reruns that included it"],
              [[code(job["job_name"]), part(job["repeated_in"], job["partial_reruns"])] for job in repeated_jobs]),
        "## Which jobs fail at random?",
        "These jobs failed and then passed in a rerun of the same commit.",
        table(["Job", "Failed and ran again", "Then passed"],
              [[code(job["job_name"]), job["failures_run_again"],
                f"{job['random_failures']} ({job['random_failures'] / job['failures_run_again']:.0%})"] for job in random_jobs]),
        "## Would automatic reruns pay off?",
    ]
    if details["sooner"] is None:
        parts.append("I did not estimate this, because bots already start most of the reruns.")
    else:
        costs = [
            ["Extra job hours per week", f"{details['extra_hours']:,.0f}"],
            ["Extra cost per week", usd(details["extra_usd"])],
            ["Cost per run, if the failures nobody reran never pass", usd(details["never_pass"])],
            ["Cost per run, if they pass half as often as the others", usd(details["pass_half_as_often"])],
            ["Cost per run, if they pass as often as the others", usd(details["pass_as_often"])],
        ]
        parts += [
            "This compares one automatic rerun after every failure with what people did.",
            table(["Measure", "Result"], [
                ["Runs green sooner per week", f"{details['sooner']:.1f}"],
                ["Typical wait removed", duration(details["saved"] / 60)],
                *([] if repository in UNCLEAR_COST else costs),
            ]),
        ]
        if repository in UNCLEAR_COST:
            parts.append("The extra cost is unclear, because three ways to estimate it differ too much.")
    parts.append("The [study results](../rerun-study-results.md) compare all projects, and the "
                 "[protocol](../rerun-study-protocol.md) explains how I calculated the numbers.")
    return "\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="DuckDB database produced by scripts/run_rerun_kpis.py")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        projects = rows(db, (ROOT / "powerbi/validation/rerun-study.sql").read_text(encoding="utf-8"))
        details = {row["repository"]: row for row in rows(db, DETAILS)}
        recommendations = rows(db, "select * from analytics.rerun_recommendations order by repository, priority")
        stopped_jobs = rows(db, "select * from analytics.rerun_fix_job_candidates where not still_failing "
                                "order by repository, random_failures desc, job_group")
        fixed = rows(db, "select * from analytics.rerun_fixed_tests where recent order by repository, last_failure desc, test")
        # The advice names a test only in the projects without a job to fix, so only they need the reason.
        quiet_tests = rows(db, "select * from analytics.rerun_random_failure_tests where not still_failing "
                               "and (repository, test) not in (select (repository, test) from analytics.rerun_fixed_tests) "
                               "and repository not in (select repository from analytics.rerun_fix_job_candidates "
                               "where still_failing) order by repository, rank")
        intervals = {(row["repository"], row["share"]): row for row in rows(db, "select * from analytics.rerun_rate_intervals")}
        comparisons = {row["project"]: row for row in rows(
            db, "select * from staging.rate_comparisons where family = 'second-rerun'")}
        jobs = {repository: [rows(db, query, [repository]) for query in (REPEATED_JOBS, RANDOM_JOBS)] for repository in details}

    PAGES.mkdir(exist_ok=True)
    summary = []
    for project in sorted(projects, key=lambda row: PROJECTS[row["repository"]].lower()):
        repository = project["repository"]
        own = [item for item in recommendations if item["repository"] == repository]
        name = repository.split("/")[1] + ".md"
        old = [job for job in stopped_jobs if job["repository"] == repository]
        old_tests = [test for test in quiet_tests if test["repository"] == repository]
        own_fixed = [test for test in fixed if test["repository"] == repository]
        shares = {share: row for (project_of, share), row in intervals.items() if project_of == repository}
        text = page(project, details[repository], own, old, old_tests, own_fixed, *jobs[repository], shares,
                    comparisons.get(repository))
        (PAGES / name).write_text(text, encoding="utf-8", newline="\n")
        link = f"[{PROJECTS[repository]}](recommendations/{name})"
        summary += [f"| {link} | {advice(item['recommendation'])} | {item['reason']} |" for item in own]

    results = RESULTS.read_text(encoding="utf-8")
    header = "| Project | Recommendation | Why |\n| --- | --- | --- |\n"
    updated, count = re.subn(re.escape(header) + r"(\|.*\n)+", lambda _: header + "\n".join(summary) + "\n", results)
    if count != 1:
        raise ValueError(f"Expected one recommendation table in {RESULTS.name}, found {count}")
    RESULTS.write_text(updated, encoding="utf-8", newline="\n")
    print(f"Wrote {len(projects)} project pages and {len(summary)} recommendations")


if __name__ == "__main__":
    main()
