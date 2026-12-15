"""Write the full write-up of the study, study.html, from the same data as the browser report.

The text is a Jinja template in scripts/study, one for each language, and every number in it is a field:

- the numbers that change with the data come from the report tables in data/gold and the analytics tables of the
  database, the same database that write_site.py checks the browser report against;
- the numbers of finished stages, such as the pilot or the day I found an error, come from scripts/study/fixed.json,
  each with the document or pull request it comes from.

A missing field stops the build, and so does a field or a fixed number that the text does not use. Some sentences
say more than a number, such as which projects wait longest. Their checks are in claims(), and the build stops when
the data no longer supports them, so the text has to be read again.

A section that waits for data is marked as pending. The write-up with a pending section can only be written as a
draft, outside the site folder that GitHub Pages publishes.
"""

import json
import re
from datetime import date
from html import escape
from math import sqrt
from pathlib import Path
from types import SimpleNamespace

import jinja2
from jinja2 import meta
from markupsafe import Markup

import study_figures as charts

STUDY = Path(__file__).resolve().parent / "study"
LANGUAGES = ("en", "pl")
Z = 1.959963984540054
# The figures and tables in the order of the text. Their numbers follow from it.
FIGURES = ["recovery", "first_study", "funnel", "rerun_rate", "second", "waiting", "cost", "automatic", "periods",
           "unstarted", "gate"]
TABLES = ["sample", "random_jobs", "prediction", "months", "unstarted", "recommendations"]
MONTH_NAMES = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"],
    "pl": ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września",
           "października", "listopada", "grudnia"],
}
SHORT_MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "pl": ["sty", "lut", "mar", "kwi", "maj", "cze", "lip", "sie", "wrz", "paź", "lis", "gru"],
}
# The labels of the charts and tables. The captions and the rest of the text are in the templates.
LABELS = {
    "en": {
        "figure": "Figure", "table": "Table", "data": "The numbers behind the figure",
        "decision": "Decision", "discovery": "Discovery", "error": "Error in my data", "pending": "Waiting for data",
        "project": "Project", "share": "Share", "of": "of", "recovery": "Recovery among reruns",
        "interval": "95% interval", "rerun": "Rerun", "green": "Turned green", "failed": "Failed runs",
        "runs": "Workflow runs", "period": "Period", "weeks": "Weeks",
        "rerun_rate": "Rerun rate", "rerun_rate_before": "Rerun rate with them", "rerun_rate_after": "Rerun rate without them",
        "failed_before": "Failed runs with them", "failed_after": "Failed runs without them",
        "with_unstarted": "With them", "without_unstarted": "Without them",
        "first_rerun": "First rerun", "second_rerun": "Second rerun", "waited": "Waited more than half",
        "time_to_green": "Typical time to green", "wait": "Typical wait", "cost": "Estimated cost",
        "per_green": "Cost per green run", "hours": "Job hours at GitHub prices", "own_hours": "Hours on own machines",
        "wait_removed": "Typical wait removed", "per_run": "Cost per run green sooner", "unclear": "unclear",
        "job": "Job with the most", "random_failures": "Random failures", "random_jobs": "Jobs",
        "top_share": "Share of the job", "original": "Original window", "all_data": "All the data",
        "too_few": "fewer than 25 reruns",
        "test_runs": "Test runs", "simple_rule": "Simple rule", "model": "Model", "difference": "Difference",
        "advice": "Recommendation", "why": "Why", "month": "Month", "with_gate": "With the gate runs",
        "without_gate": "Without them", "first_study": "first study",
        "stage": "Stage", "count": "Runs", "sample": "a random sample", "all_runs": "all runs",
        "funnel_runs": "Workflow runs", "funnel_reported": "Reported as failed by GitHub",
        "funnel_failed": "Failed runs in the study", "funnel_rerun": "Rerun", "funnel_green": "Turned green",
    },
    "pl": {
        "figure": "Wykres", "table": "Tabela", "data": "Liczby za wykresem",
        "decision": "Decyzja", "discovery": "Odkrycie", "error": "Błąd w moich danych", "pending": "Czeka na dane",
        "project": "Projekt", "share": "Odsetek", "of": "z", "recovery": "Skuteczność ponowień",
        "interval": "Przedział 95%", "rerun": "Ponowione", "green": "Zielone", "failed": "Nieudane przebiegi",
        "runs": "Przebiegi workflow", "period": "Okres", "weeks": "Tygodnie",
        "rerun_rate": "Odsetek ponowień", "rerun_rate_before": "Odsetek ponowień z nimi",
        "rerun_rate_after": "Odsetek ponowień bez nich",
        "failed_before": "Nieudane przebiegi z nimi", "failed_after": "Nieudane przebiegi bez nich",
        "with_unstarted": "Z nimi", "without_unstarted": "Bez nich",
        "first_rerun": "Pierwsze ponowienie", "second_rerun": "Drugie ponowienie", "waited": "Czekanie ponad połowę czasu",
        "time_to_green": "Typowy czas do zielonego", "wait": "Typowe czekanie", "cost": "Szacowany koszt",
        "per_green": "Koszt na zielony przebieg", "hours": "Godziny jobów według cennika",
        "own_hours": "Godziny na własnych maszynach",
        "wait_removed": "Usunięte typowe czekanie", "per_run": "Koszt na przebieg zielony wcześniej", "unclear": "niepewny",
        "job": "Job z największą liczbą", "random_failures": "Losowe awarie", "random_jobs": "Joby",
        "top_share": "Udział joba", "original": "Pierwotne okno", "all_data": "Wszystkie dane",
        "too_few": "mniej niż 25 ponowień",
        "test_runs": "Ponowienia testowe", "simple_rule": "Prosta reguła", "model": "Model", "difference": "Różnica",
        "advice": "Rekomendacja", "why": "Dlaczego", "month": "Miesiąc", "with_gate": "Z przebiegami bramki",
        "without_gate": "Bez nich", "first_study": "pierwsze badanie",
        "stage": "Etap", "count": "Przebiegi", "sample": "losowa próba", "all_runs": "wszystkie przebiegi",
        "funnel_runs": "Przebiegi workflow", "funnel_reported": "Nieudane według GitHuba",
        "funnel_failed": "Nieudane przebiegi w badaniu", "funnel_rerun": "Ponowione", "funnel_green": "Przeszły na zielono",
    },
}
# The recommendations come from SQL in English. In Polish each one is rewritten from its pattern, with the numbers in
# Polish style, and a text that matches no pattern stops the build, so a new rule cannot reach the page untranslated.
COUNT = r"(\d[\d,]*)"
RECOMMENDATIONS_PL = [
    (r"Fix this job first: (.+)", "Najpierw napraw ten job: {0}"),
    (r"Then fix this job: (.+)", "Potem napraw ten job: {0}"),
    (r"Fix these jobs first: (.+)", "Najpierw napraw te joby: {0}"),
    (r"Find the tests that fail at random", "Znajdź testy, które padają losowo"),
    (r"Check the failure before a second rerun", "Sprawdź awarię przed drugim ponowieniem"),
    (r"Rerun the failed jobs once, automatically", "Raz automatycznie ponów joby, które padły"),
    (r"Limit the reruns that bots start", "Ogranicz ponowienia uruchamiane przez boty"),
]
REASONS_PL = [
    (rf"It ran again after {COUNT} failures and passed {COUNT} times on the same commit, the last time on (\w+) (\d+)\.",
     "Po {0} awariach uruchomiono go ponownie i przeszedł na tym samym commicie {1}, ostatnio {2}."),
    (rf"Together, their shards ran again after {COUNT} failures and passed {COUNT} times on the same commit\.",
     "Ich shardy uruchomiono ponownie łącznie po {0} awariach i przeszły na tym samym commicie {1}."),
    (rf"In the last four weeks, {COUNT} jobs failed at random {COUNT} times\.",
     "W ostatnich czterech tygodniach losowe awarie wystąpiły w {0} jobach (łącznie {1})."),
    (rf"{COUNT} of {COUNT} second reruns succeeded, compared with {COUNT} of {COUNT} first ones\.",
     "Udane drugie ponowienia: {0} z {1}, wobec {2} z {3} pierwszych."),
    (r"People typically wait ([\d.]+) hours to rerun\. Removing the wait costs about \$([\d.]+) per run\.",
     "Ludzie zwykle czekają z ponowieniem {0} h. Usunięcie czekania kosztuje około {1} na przebieg."),
    (rf"{COUNT} of {COUNT} reruns that a bot started failed again, and took {COUNT} job hours\.",
     "Po ponowieniu przez bota awaria wróciła w {0} z {1} przypadków, co zajęło {2} h pracy jobów."),
]


class Formats:
    """Numbers, shares, money, durations, and dates in the conventions of one language."""

    def __init__(self, language):
        self.language = language

    def number(self, value, digits=0):
        if value is None:
            return "–"
        text = f"{value:,.{digits}f}"
        if self.language == "pl":
            # Polish groups thousands with a space only from five digits, and writes a decimal comma.
            grouped = abs(value) >= 10000
            text = text.replace(",", " " if grouped else "").replace(".", ",")
        return text

    def words(self, value):
        """Small whole numbers as words, as in running text: nine projects."""
        names = {"en": "zero one two three four five six seven eight nine ten",
                 "pl": "zero jeden dwa trzy cztery pięć sześć siedem osiem dziewięć dziesięć"}[self.language].split()
        return names[value] if 0 <= value < len(names) else self.number(value)

    def share(self, value, digits=1):
        return "–" if value is None else self.number(value * 100, digits) + "%"

    def interval(self, low, high, digits=1):
        if low is None:
            return "–"
        return f"{self.number(low * 100, digits)}–{self.number(high * 100, digits)}%"

    def usd(self, value, digits=2):
        if value is None:
            return "–"
        text = self.number(value, digits)
        return f"${text}" if self.language == "en" else f"{text} USD"

    def duration(self, minutes):
        """Under 1 min, 24 min, or 1.7 h."""
        if minutes is None:
            return "–"
        if minutes < 1:
            return "under 1 min" if self.language == "en" else "poniżej 1 min"
        if minutes < 60:
            return f"{self.number(minutes)} min"
        return f"{self.number(minutes / 60, 1)} h"

    def day(self, value):
        """November 22, 2026, or 22 listopada 2026."""
        if self.language == "pl":
            return f"{value.day} {MONTH_NAMES['pl'][value.month - 1]} {value.year}"
        return f"{MONTH_NAMES['en'][value.month - 1]} {value.day}, {value.year}"

    def short_day(self, value):
        """Nov 22, or 22 lis, for the periods in the tables."""
        if self.language == "pl":
            return f"{value.day} {SHORT_MONTHS['pl'][value.month - 1]}"
        return f"{SHORT_MONTHS['en'][value.month - 1]} {value.day}"

    def month(self, value):
        return f"{SHORT_MONTHS[self.language][value.month - 1]} {value.year}"

    def long_month(self, value):
        """November 2026, or listopad 2026."""
        names = {"en": MONTH_NAMES["en"],
                 "pl": ["styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec", "lipiec", "sierpień", "wrzesień",
                        "październik", "listopad", "grudzień"]}[self.language]
        return f"{names[value.month - 1]} {value.year}"

    def period(self, first, last):
        """Sep 28 – Nov 22, 2026, or 28 wrz – 22 lis 2026, with the year once when both days fall in it."""
        start = self.short_day(first) if first.year == last.year else self.short_day(first) + (
            f" {first.year}" if self.language == "pl" else f", {first.year}")
        end = f"{self.short_day(last)} {last.year}" if self.language == "pl" else f"{self.short_day(last)}, {last.year}"
        return f'<span class="nowrap">{start}</span> – <span class="nowrap">{end}</span>'

    def points(self, value, digits=1):
        """A difference of two shares in percentage points, with its sign: +9.7 or −6.1."""
        sign = "+" if value > 0 else "−" if value < 0 else ""
        return sign + self.number(abs(value) * 100, digits)

    def listing(self, items):
        """A, B, and C, or A, B i C."""
        items = [getattr(item, "name", item) for item in items]
        last = " and " if self.language == "en" else " i "
        if len(items) < 3:
            return last.join(items)
        return ", ".join(items[:-1]) + ("," if self.language == "en" else "") + last + items[-1]

    def of(self, part, whole):
        return f"{self.number(part)} {LABELS[self.language]['of']} {self.number(whole)}"


def wilson(successes, trials):
    """The 95% Wilson interval of a share, the same as in the reports. None below 25 trials."""
    if not trials or trials < 25:
        return None, None
    p = successes / trials
    centre = (p + Z**2 / (2 * trials)) / (1 + Z**2 / trials)
    half = Z * sqrt(p * (1 - p) / trials + Z**2 / (4 * trials**2)) / (1 + Z**2 / trials)
    return centre - half, centre + half


def ratio(part, whole):
    return part / whole if whole else None


def key(repository):
    """vscode for microsoft/vscode and nextjs for vercel/next.js, so the template can write P.nextjs."""
    return re.sub(r"[^a-z0-9]", "", repository.split("/")[1])


def read_fixed():
    raw = json.loads((STUDY / "fixed.json").read_text(encoding="utf-8"))
    fixed = {}
    for name, item in raw.items():
        if name.startswith("_"):
            continue
        if "value" not in item or not item.get("source", "").startswith("https://"):
            raise ValueError(f"fixed.json: {name} needs a value and the address of its source")
        value = item["value"]
        if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            value = date.fromisoformat(value)
        fixed[name] = value
    return fixed


# The job with the most random failures. Jobs with the same number are sorted by name, as in rerun_recommendations.sql,
# so the same data always gives the same job.
RANDOM_JOBS = """
    select repository, count(*) as jobs, sum(random_failures) as failures,
        first(job_group order by random_failures desc, job_group) as top_job, max(random_failures) as top_failures
    from analytics.rerun_random_failure_jobs where random_failures > 0 group by repository
"""


def records(db, query):
    cursor = db.execute(query)
    names = [column[0] for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def collect(gold, analytics, results):
    """Every number of the write-up that changes with the data.

    gold reads the report tables, analytics is the database, and results are the rows of
    powerbi/validation/rerun-study.sql, which the browser report and the Power BI report match.
    """
    projects = {row["repository"]: row for row in records(gold, "select * from report_projects")}
    by_result = {row["repository"]: row for row in results}
    starters = {}
    for row in records(analytics, "select repository, started_by, rerun_runs, recovered_runs "
                                  "from analytics.rerun_recovery_by_starter"):
        starters.setdefault(row["repository"], {})[row["started_by"]] = row
    numbers = {row["repository"]: row for row in records(gold, """
        select repository,
            count(*) filter (where first_rerun_succeeded is not null) as first_reruns,
            count(*) filter (where first_rerun_succeeded) as first_successes,
            count(*) filter (where second_rerun_succeeded is not null) as second_reruns,
            count(*) filter (where second_rerun_succeeded) as second_successes
        from report_failed_runs group by repository""")}
    times = {row["repository"]: row for row in records(analytics, """
        select repository, count(*) as runs,
            median(seconds_to_green) / 60 as median_minutes,
            quantile_cont(seconds_to_green, 0.25) / 60 as low_minutes,
            quantile_cont(seconds_to_green, 0.75) / 60 as high_minutes,
            median(seconds_before_successful_rerun) / 60 as wait_minutes,
            median(seconds_to_green - seconds_before_successful_rerun) / 60 as rerun_minutes,
            avg((seconds_before_successful_rerun > seconds_to_green / 2)::int) as waited_most
        from analytics.rerun_recovery_times group by repository""")}
    automatic = {row["repository"]: row for row in records(analytics, """
        select repository, weeks, sooner_runs, median_seconds_saved, extra_job_hours, extra_usd
        from analytics.rerun_automatic_reruns where assumption = 'never pass'""")}
    # The jobs that failed at random, with the shards of a job counted as one job, as in the recommendations.
    random_jobs = {row["repository"]: row for row in records(analytics, RANDOM_JOBS)}
    corrections = records(gold, """
        select repository, first_result, sum(runs) as runs, sum(rerun_runs) as rerun_runs,
            sum(recovered_runs) as recovered_runs
        from report_corrections group by all""")

    P = {}
    for repository, project in projects.items():
        result = by_result[repository]
        failed, rerun, green = result["failed_runs"], result["rerun_runs"], result["recovered_runs"]
        low, high = wilson(green, rerun)
        person = starters.get(repository, {}).get("person", {"rerun_runs": 0, "recovered_runs": 0})
        bot = starters.get(repository, {}).get("bot", {"rerun_runs": 0, "recovered_runs": 0})
        count = numbers[repository]
        time = times[repository]
        auto = automatic.get(repository)
        random_job = random_jobs.get(repository)
        mine = {row["first_result"]: row for row in corrections if row["repository"] == repository}
        reported = sum(row["runs"] for row in mine.values())
        reported_rerun = sum(row["rerun_runs"] for row in mine.values())
        started = {k: v for k, v in mine.items() if k != "never_started"}
        P[key(repository)] = SimpleNamespace(
            repository=repository, name=project["project"], first_day=project["first_day"],
            last_day=project["last_day"], weeks=((project["last_day"] - project["first_day"]).days + 1) // 7,
            all_jobs_read=project["all_jobs_read"], listed_runs=project["listed_runs"],
            runs_on_github=project["runs_on_github"], has_cost=project["has_cost_month"],
            runs=result["workflow_runs"], failed=failed, rerun=rerun, green=green,
            rate=ratio(rerun, failed), recovery=ratio(green, rerun), low=low, high=high,
            person_rerun=person["rerun_runs"], person_green=person["recovered_runs"],
            bot_rerun=bot["rerun_runs"], bot_green=bot["recovered_runs"],
            bot_share=ratio(bot["rerun_runs"], bot["rerun_runs"] + person["rerun_runs"]),
            person_recovery=ratio(person["recovered_runs"], person["rerun_runs"]),
            bot_recovery=ratio(bot["recovered_runs"], bot["rerun_runs"]),
            first_reruns=count["first_reruns"], first_successes=count["first_successes"],
            second_reruns=count["second_reruns"], second_successes=count["second_successes"],
            first_success=ratio(count["first_successes"], count["first_reruns"]),
            second_success=ratio(count["second_successes"], count["second_reruns"]),
            minutes_to_green=result["minutes_to_green"], low_minutes=time["low_minutes"],
            high_minutes=time["high_minutes"], wait_minutes=time["wait_minutes"],
            rerun_minutes=time["rerun_minutes"], waited_most=time["waited_most"],
            cost=float(result["cost_usd"] or 0), cost_per_green=result["cost_per_green_run"],
            priced_hours=result["priced_hours"], own_hours=result["own_machine_hours"],
            random_failures=random_job and random_job["failures"], random_jobs=random_job and random_job["jobs"],
            random_top_job=random_job and random_job["top_job"],
            random_top_share=random_job and random_job["top_failures"] / random_job["failures"],
            auto_sooner=auto and auto["sooner_runs"] / auto["weeks"],
            auto_wait=auto and auto["median_seconds_saved"] / 60,
            auto_hours=auto and auto["extra_job_hours"] / auto["weeks"],
            auto_usd=auto and float(auto["extra_usd"]) / auto["weeks"],
            auto_per_run=auto and float(auto["extra_usd"]) / auto["sooner_runs"],
            reported=reported, unstarted=mine.get("never_started", {}).get("runs", 0),
            gate=mine.get("stopped_by_gate", {}).get("runs", 0),
            reported_rerun=reported_rerun,
            rate_reported=ratio(reported_rerun, reported),
            rate_started=ratio(sum(row["rerun_runs"] for row in started.values()),
                               sum(row["runs"] for row in started.values())),
            started_failed=sum(row["runs"] for row in started.values()),
            started_rerun=sum(row["rerun_runs"] for row in started.values()),
            started_green=sum(row["recovered_runs"] for row in started.values()),
        )
    order = sorted(P.values(), key=lambda p: p.name.lower())
    total = lambda field: sum(getattr(p, field) for p in P.values())
    values = dict(
        P=P,
        projects=order,
        total_runs=total("runs"), total_failed=total("failed"), total_rerun=total("rerun"),
        total_green=total("green"), total_reported=total("reported"), total_unstarted=total("unstarted"),
        total_gate=total("gate"), total_cost=total("cost"),
        first_day=min(p.first_day for p in P.values()), last_day=max(p.last_day for p in P.values()),
        cost_month=records(gold, "select max(cost_month) as month from report_projects")[0]["month"],
    )
    # The months in which every project has data, for the table of the recovery by month.
    common = max(p.first_day for p in P.values()).replace(day=1)
    values["months"] = records(gold, f"""
        select repository, month, status, rerun_runs, recovered_runs
        from report_months where month >= '{common}' order by month""")
    values["recommendations"] = records(gold, """
        select r.repository, p.project, r.recommendation, r.reason
        from report_recommendations as r join report_projects as p using (repository)
        order by p.project, r.recommendation""")
    values["gate_months"] = records(gold, """
        select month,
            sum(rerun_runs) filter (where first_result = 'failure') as rerun,
            sum(recovered_runs) filter (where first_result = 'failure') as green,
            sum(rerun_runs) as rerun_all, sum(recovered_runs) as green_all
        from report_corrections where repository = 'pytorch/pytorch' and first_result <> 'never_started'
        group by month order by month""")
    return values


def without_cost(v, fixed):
    """The projects whose extra job time for automatic reruns is too uncertain for a cost, as in the protocol."""
    for p in v["P"].values():
        if p.repository in fixed["auto_no_cost"]:
            p.auto_hours = p.auto_usd = p.auto_per_run = None
    return v


def claims(v, fixed):
    """The sentences of the text that say more than one number. The build stops if the data no longer shows them."""
    P = v["P"]
    people = [p for p in P.values() if p.bot_share is not None and p.bot_share < 0.5]
    v["people_projects"] = len(people)
    v["people_low"] = min(p.recovery for p in people)
    v["people_high"] = max(p.recovery for p in people)
    ranked = sorted(P.values(), key=lambda p: p.recovery)
    v["lowest"], v["highest"] = ranked[0], ranked[-1]
    by_time = sorted(P.values(), key=lambda p: p.minutes_to_green)
    slowest = by_time[-3:]
    v["slowest"], v["fastest"] = slowest, by_time[0]
    priced = [p for p in P.values() if p.has_cost]
    v["costliest"] = max(priced, key=lambda p: p.cost)
    v["priced_projects"] = len(priced)
    v["unpriced"] = sorted(p.name for p in P.values() if not p.has_cost)
    v["own_machines"] = sorted(p.name for p in priced if p.own_hours)
    rises = sorted(P.values(), key=lambda p: p.rate_started - p.rate_reported)
    projects_with = lambda start: sorted({r["project"] for r in v["recommendations"] if r["recommendation"].startswith(start)})
    v["fix_projects"] = projects_with("Fix")
    v["find_projects"] = projects_with("Find")
    v["auto_projects"] = projects_with("Rerun")
    v["second_projects"] = projects_with("Check")
    v["bot_projects"] = projects_with("Limit")
    # Random failures: the projects in which one job has most of them, and the largest share of one job elsewhere.
    spread = [p for p in P.values() if p.random_failures]
    v["one_job"] = [p for p in spread if p.random_top_share > 0.5]
    v["spread_low"] = min(p.random_top_share for p in spread if p.random_top_share <= 0.5)
    v["spread_high"] = max(p.random_top_share for p in spread if p.random_top_share <= 0.5)
    seconds = [p for p in P.values() if p.second_reruns >= 25 and p.name not in v["second_projects"]]
    weekly = sorted((p for p in P.values() if p.auto_usd is not None), key=lambda p: -p.auto_usd)
    month = lambda repository, number: next(m for m in v["months"]
                                            if m["repository"] == repository and m["month"].month == number)
    summer = [ratio(month("containerd/containerd", n)["recovered_runs"], month("containerd/containerd", n)["rerun_runs"])
              for n in (6, 7, 8)]
    autumn = [ratio(month("containerd/containerd", n)["recovered_runs"], month("containerd/containerd", n)["rerun_runs"])
              for n in (10, 11)]
    checks = [
        (v["lowest"].repository == "pytorch/pytorch", "PyTorch has the lowest recovery"),
        (P["pytorch"].bot_share > 0.5, "bots start most PyTorch reruns"),
        (all(p.wait_minutes > p.rerun_minutes for p in slowest),
         "in the slowest projects most of the time passes before the successful rerun"),
        (all(p.wait_minutes > 60 for p in slowest), "in the slowest projects a failed run waits more than an hour"),
        (max(P.values(), key=lambda p: p.waited_most).repository == "moby/moby",
         "Moby has the largest share of runs that waited most of the time"),
        (v["highest"].low > v["lowest"].high, "the intervals at the top and at the bottom do not overlap"),
        ({p.repository for p in rises[-2:]} == {"pytorch/pytorch", "microsoft/vscode"},
         "leaving out the runs that never started raised the rerun rates of PyTorch and VS Code the most"),
        (P["pytorch"].bot_share > 0.5 and P["airflow"].bot_share < 0.5, "bots start most PyTorch reruns, not Airflow's"),
        ({p.repository for p in weekly[:2]} == {"microsoft/vscode", "vercel/next.js"}
         and all(p.auto_wait < 30 for p in weekly[:2]),
         "automatic reruns would cost the most a week in VS Code and Next.js, where people rerun within minutes"),
        (all(p.rate_started > p.rate_reported for p in P.values() if p.unstarted),
         "leaving out the runs that never started raises every rerun rate"),
        (P["pytorch"].bot_recovery < P["pytorch"].person_recovery, "a person's rerun helps more often in PyTorch"),
        (P["airflow"].bot_recovery > P["airflow"].person_recovery, "a bot's rerun helps more often in Airflow"),
        (all(abs(p.first_success - p.second_success) < 0.1 for p in seconds),
         "outside the projects with the second-rerun advice, the first and second reruns succeed about as often"),
        ([p.repository for p in v["one_job"]] == ["angular/angular"], "only in Angular one job has most random failures"),
        (all(any(r["project"] == p.name for r in v["recommendations"]) for p in P.values()),
         "every project gets a recommendation"),
        (min(summer) > max(autumn), "containerd turned more failures green in each summer month than in October and November"),
        (v["unpriced"] == ["PyTorch (Meta)"], "only PyTorch has no cost month"),
        (max(weekly, key=lambda p: p.auto_wait).repository == "netty/netty"
         and P["netty"].auto_per_run > fixed["auto_max_usd"], "Netty waits longest, but its automatic rerun costs too much"),
    ]
    for holds, sentence in checks:
        if not holds:
            raise ValueError(f"The write-up says that {sentence}, but the data no longer shows it. Read the text again.")
    return v


class Document:
    """Numbers the figures and tables of one language in the order of the text, and builds them."""

    def __init__(self, language, values, fmt, fixed):
        self.language, self.values, self.fmt, self.fixed = language, values, fmt, fixed
        self.label = LABELS[language]
        self.placed = {"fig": [], "tab": []}

    def number(self, kind, name):
        order = FIGURES if kind == "fig" else TABLES
        if name not in order:
            raise ValueError(f"{name} is not in the list of {'figures' if kind == 'fig' else 'tables'}")
        return order.index(name) + 1

    def ref(self, name, kind=None):
        kind = kind or ("fig" if name in FIGURES else "tab")
        word = self.label["figure" if kind == "fig" else "table"]
        return Markup(f'<a href="#{kind}-{name}">{word} {self.number(kind, name)}</a>')

    def figure(self, name, caller=None):
        number = self.number("fig", name)
        self.placed["fig"].append(name)
        chart, table = getattr(self, f"_{name}")()
        return Markup(f'<figure class="figure" id="fig-{name}" data-figure="{name}">'
                      f'<figcaption><span class="figure-number">{self.label["figure"]} {number}.</span> '
                      f'{caller()}</figcaption>{chart}{table}</figure>')

    def table(self, name, caller=None):
        number = self.number("tab", name)
        self.placed["tab"].append(name)
        head, body, numeric = getattr(self, f"_table_{name}")()
        align = lambda i: ' class="num"' if i in numeric else ""
        cells = "".join(f'<th scope="col"{align(i)}>{escape(h)}</th>' for i, h in enumerate(head))
        lines = "".join("<tr>" + "".join((f'<th scope="row">{c}</th>' if i == 0 else f"<td{align(i)}>{c}</td>")
                                         for i, c in enumerate(row)) + "</tr>" for row in body)
        return Markup(f'<figure class="table" id="tab-{name}"><figcaption><span class="figure-number">'
                      f'{self.label["table"]} {number}.</span> {caller()}</figcaption>'
                      f'<div class="scroll" tabindex="0" role="region" aria-labelledby="tab-{name}">'
                      f'<table><thead><tr>{cells}</tr></thead><tbody>{lines}</tbody></table></div></figure>')

    def box(self, kind, title, anchor="", caller=None):
        ident = f' id="{anchor}"' if anchor else ""
        return Markup(f'<aside class="box {kind}"{ident}><p class="box-kind">{self.label[kind]}</p>'
                      f'<h4>{escape(title)}</h4>{caller()}</aside>')

    def pending(self, caller=None):
        return Markup(f'<aside class="box pending" data-pending><p class="box-kind">{self.label["pending"]}</p>'
                      f'{caller()}</aside>')

    # The figures. Each returns the chart and the table of its numbers.
    def _percent_ticks(self, top=1.0, step=0.25):
        ticks, value = [], 0.0
        while value <= top + 1e-9:
            ticks.append((value, self.fmt.share(value, 0)))
            value += step
        return ticks

    def _recovery(self):
        f, L = self.fmt, self.label
        rows = sorted(self.values["projects"], key=lambda p: -p.recovery)
        chart = charts.dots([(p.name, p.recovery, p.low, p.high, f"{f.share(p.recovery)} "
                              f'<span class="muted">{f.of(p.green, p.rerun)}</span>') for p in rows],
                            1.0, self._percent_ticks(), L["recovery"])
        table = charts.data_table([L["project"], L["rerun"], L["green"], L["recovery"], L["interval"]],
                                  [[p.name, (f.number(p.rerun), None), (f.number(p.green), None),
                                    (f.share(p.recovery), p.recovery),
                                    (f.interval(p.low, p.high), f"{p.low:.6f}|{p.high:.6f}")] for p in rows],
                                  L["data"])
        return charts.legend([("key-point", L["recovery"]), ("key-range", L["interval"])]) + chart, table

    def _first_study(self):
        f, L, F = self.fmt, self.label, self.fixed
        first = [("TypeScript", F["first_typescript_green"], F["first_typescript_rerun"]),
                 ("Guava", F["first_guava_green"], F["first_guava_rerun"]),
                 ("Docker Compose", F["first_compose_green"], F["first_compose_rerun"])]
        rows = []
        for name, green, rerun in first:
            low, high = wilson(green, rerun) if rerun >= 25 else _wilson_any(green, rerun)
            rows.append((f"{name} ({L['first_study']})", green / rerun, low, high, green, rerun))
        for p in sorted(self.values["projects"], key=lambda p: -p.rerun)[:3]:
            rows.append((p.name, p.recovery, p.low, p.high, p.green, p.rerun))
        chart = charts.dots([(name, value, low, high, f"{f.share(value)} "
                              f'<span class="muted">{f.of(green, rerun)}</span>')
                             for name, value, low, high, green, rerun in rows],
                            1.0, self._percent_ticks(), L["recovery"])
        table = charts.data_table([L["project"], L["recovery"], L["interval"]],
                                  [[name, (f.share(value), value), (f.interval(low, high), f"{low:.6f}|{high:.6f}")]
                                   for name, value, low, high, green, rerun in rows], L["data"])
        return chart, table

    def _funnel(self):
        f, L, v = self.fmt, self.label, self.values
        steps = [(L["funnel_runs"], v["total_runs"]), (L["funnel_reported"], v["total_reported"]),
                 (L["funnel_failed"], v["total_failed"]), (L["funnel_rerun"], v["total_rerun"]),
                 (L["funnel_green"], v["total_green"])]
        step = 20000
        ticks = [(value, f.number(value)) for value in range(0, (v["total_runs"] // step + 1) * step + 1, step)]
        chart = charts.bars([(label, count, f.number(count)) for label, count in steps], ticks[-1][0], ticks, L["count"])
        table = charts.data_table([L["stage"], L["count"]], [[label, (f.number(count), count)] for label, count in steps],
                                  L["data"])
        return chart, table

    def _rerun_rate(self):
        f, L = self.fmt, self.label
        rows = sorted(self.values["projects"], key=lambda p: -p.rate)
        chart = charts.bars([(p.name, p.rate, f"{f.share(p.rate)} <span class=\"muted\">{f.of(p.rerun, p.failed)}</span>")
                             for p in rows], 0.5, self._percent_ticks(0.5, 0.1), L["rerun_rate"])
        table = charts.data_table([L["project"], L["failed"], L["rerun"], L["rerun_rate"]],
                                  [[p.name, (f.number(p.failed), None), (f.number(p.rerun), None),
                                    (f.share(p.rate), p.rate)] for p in rows], L["data"])
        return chart, table

    def _second(self):
        f, L = self.fmt, self.label
        rows = [p for p in sorted(self.values["projects"], key=lambda p: -p.second_reruns) if p.second_reruns >= 25]
        chart = charts.dumbbells([(p.name, p.first_success, p.second_success,
                                   f"{f.share(p.first_success, 0)} → {f.share(p.second_success, 0)}") for p in rows],
                                 1.0, self._percent_ticks(), L["share"])
        table = charts.data_table([L["project"], L["first_rerun"], L["second_rerun"]],
                                  [[p.name, (f"{f.share(p.first_success, 0)} ({f.of(p.first_successes, p.first_reruns)})",
                                             p.first_success),
                                    (f"{f.share(p.second_success, 0)} ({f.of(p.second_successes, p.second_reruns)})",
                                     p.second_success)] for p in rows], L["data"])
        return charts.legend([("key-before", L["first_rerun"]), ("key-point", L["second_rerun"])]) + chart, table

    def _waiting(self):
        f, L = self.fmt, self.label
        rows = sorted(self.values["projects"], key=lambda p: -p.waited_most)
        chart = charts.bars([(p.name, p.waited_most, f"{f.share(p.waited_most, 0)} "
                              f'<span class="muted">{f.duration(p.wait_minutes)} / {f.duration(p.minutes_to_green)}</span>')
                             for p in rows], 1.0, self._percent_ticks(), L["waited"])
        table = charts.data_table([L["project"], L["waited"], L["wait"], L["time_to_green"]],
                                  [[p.name, (f.share(p.waited_most, 0), p.waited_most), (f.duration(p.wait_minutes), None),
                                    (f.duration(p.minutes_to_green), None)] for p in rows], L["data"])
        return chart, table

    def _cost(self):
        f, L = self.fmt, self.label
        rows = sorted([p for p in self.values["projects"] if p.has_cost], key=lambda p: -p.cost)
        top = max(p.cost for p in rows)
        step = 250 if top <= 1500 else 500
        ticks = [(value, f.usd(value, 0)) for value in range(0, int(top // step + 2) * step, step)]
        top = ticks[-1][0]
        chart = charts.bars([(p.name, p.cost, f"{f.usd(p.cost, 0)} <span class=\"muted\">{f.usd(p.cost_per_green)}</span>")
                             for p in rows], top, ticks, L["cost"])
        table = charts.data_table([L["project"], L["cost"], L["per_green"], L["hours"], L["own_hours"]],
                                  [[p.name, (f.usd(p.cost, 0), p.cost), (f.usd(p.cost_per_green), None),
                                    (f.number(p.priced_hours), None), (f.number(p.own_hours), None)] for p in rows],
                                  L["data"])
        return chart, table

    def _automatic(self):
        f, L = self.fmt, self.label
        rows = sorted([p for p in self.values["projects"] if p.auto_wait is not None], key=lambda p: -p.auto_wait)
        top = max(p.auto_wait for p in rows) / 60
        ticks = [(hours * 60, f"{f.number(hours)} h") for hours in range(0, int(top) + 2)]
        chart = charts.bars([(p.name, p.auto_wait, f"{f.duration(p.auto_wait)} <span class=\"muted\">"
                              f"{f.usd(p.auto_per_run) if p.auto_per_run is not None else L['unclear']}</span>")
                             for p in rows], ticks[-1][0], ticks, L["wait_removed"])
        table = charts.data_table([L["project"], L["wait_removed"], L["per_run"]],
                                  [[p.name, (f.duration(p.auto_wait), p.auto_wait),
                                    (f.usd(p.auto_per_run) if p.auto_per_run is not None else L["unclear"], None)]
                                   for p in rows], L["data"])
        return chart, table

    def _periods(self):
        f, L = self.fmt, self.label
        original = {row["repository"]: row for row in self.fixed["period_original"]}
        rows = []
        for p in sorted(self.values["projects"], key=lambda p: -p.recovery):
            before = original[p.repository]
            share = before["green"] / before["rerun"]
            rows.append((p, share, before))
        chart = charts.dumbbells([(p.name, share, p.recovery, f"{f.share(share, 0)} → {f.share(p.recovery, 0)}")
                                  for p, share, before in rows], 1.0, self._percent_ticks(), L["recovery"])
        table = charts.data_table([L["project"], L["original"], L["all_data"]],
                                  [[p.name, (f"{f.share(share, 0)} ({f.of(before['green'], before['rerun'])})", share),
                                    (f"{f.share(p.recovery, 0)} ({f.of(p.green, p.rerun)})", p.recovery)]
                                   for p, share, before in rows], L["data"])
        return charts.legend([("key-before", L["original"]), ("key-point", L["all_data"])]) + chart, table

    def _unstarted(self):
        f, L = self.fmt, self.label
        rows = sorted([p for p in self.values["projects"] if p.unstarted], key=lambda p: p.rate_reported - p.rate_started)
        chart = charts.dumbbells([(p.name, p.rate_reported, p.rate_started,
                                   f"{f.share(p.rate_reported)} → {f.share(p.rate_started)}") for p in rows],
                                 0.5, self._percent_ticks(0.5, 0.1), L["rerun_rate"])
        table = charts.data_table([L["project"], L["rerun_rate_before"], L["rerun_rate_after"]],
                                  [[p.name, (f.share(p.rate_reported), p.rate_reported),
                                    (f.share(p.rate_started), p.rate_started)] for p in rows], L["data"])
        return charts.legend([("key-before", L["with_unstarted"]), ("key-point", L["without_unstarted"])]) + chart, table

    def _gate(self):
        f, L = self.fmt, self.label
        rows = [m for m in self.values["gate_months"] if m["rerun_all"]]
        lines = []
        for m in rows:
            with_gate, without = ratio(m["green_all"], m["rerun_all"]), ratio(m["green"], m["rerun"])
            lines.append((f.month(m["month"]), with_gate, without,
                          f"{f.share(with_gate, 0)} → {f.share(without, 0)} "
                          f'<span class="muted">{f.of(m["green"], m["rerun"])}</span>'))
        chart = charts.dumbbells(lines, 1.0, self._percent_ticks(), L["recovery"])
        table = charts.data_table([L["month"], L["with_gate"], L["without_gate"]],
                                  [[m, (f"{f.share(a, 0)}", a), (f"{f.share(b, 0)}", b)] for m, a, b, _ in lines],
                                  L["data"])
        return charts.legend([("key-before", L["with_gate"]), ("key-point", L["without_gate"])]) + chart, table

    # The tables. Each returns the head, the rows, and the columns that hold numbers.
    def _table_sample(self):
        f, L = self.fmt, self.label
        body = [[escape(p.name), f.period(p.first_day, p.last_day), f.number(p.weeks), f.number(p.runs),
                 f.number(p.failed), f.number(p.rerun), f.number(p.green)] for p in self.values["projects"]]
        return [L["project"], L["period"], L["weeks"], L["runs"], L["failed"], L["rerun"], L["green"]], body, {2, 3, 4, 5, 6}

    def _table_random_jobs(self):
        f, L = self.fmt, self.label
        rows = sorted([p for p in self.values["projects"] if p.random_failures], key=lambda p: -p.random_top_share)
        body = [[escape(p.name), f.number(p.random_failures), f.number(p.random_jobs),
                 f"<code>{escape(p.random_top_job)}</code>", f.share(p.random_top_share, 0)] for p in rows]
        return [L["project"], L["random_failures"], L["random_jobs"], L["job"], L["top_share"]], body, {1, 2, 4}

    def _table_months(self):
        """The recovery of each project by month. A month with fewer than 25 rerun failures is shown in gray."""
        f, L = self.fmt, self.label
        months = sorted({m["month"] for m in self.values["months"]})
        cells = {(m["repository"], m["month"]): m for m in self.values["months"]}
        body = []
        for p in sorted(self.values["projects"], key=lambda p: -p.recovery):
            row = [escape(p.name)]
            for month in months:
                m = cells.get((p.repository, month))
                if not m or not m["rerun_runs"]:
                    row.append("–")
                    continue
                text = f.share(m["recovered_runs"] / m["rerun_runs"], 0)
                if m["rerun_runs"] < 25:
                    text = f'<span class="muted" title="{L["too_few"]}">{text}</span>'
                row.append(text)
            body.append(row)
        return [L["project"]] + [f.month(month) for month in months], body, set(range(1, len(months) + 1))

    def _table_prediction(self):
        f, L = self.fmt, self.label
        body = [[escape(r["project"]), f.number(r["test"]), f.number(r["rule"], 3), f.number(r["model"], 3),
                 f"{'+' if r['gain'] > 0 else ''}{f.number(r['gain'], 3)}"] for r in self.fixed["prediction_projects"]]
        return [L["project"], L["test_runs"], L["simple_rule"], L["model"], L["difference"]], body, {1, 2, 3, 4}

    def _table_unstarted(self):
        f, L = self.fmt, self.label
        rows = sorted([p for p in self.values["projects"] if p.unstarted], key=lambda p: -p.unstarted)
        body = [[escape(p.name), f.number(p.started_failed + p.unstarted), f.number(p.started_failed),
                 f.share(p.rate_reported), f.share(p.rate_started)] for p in rows]
        return [L["project"], L["failed_before"], L["failed_after"], L["rerun_rate_before"], L["rerun_rate_after"]], body, {1, 2, 3, 4}

    def _table_recommendations(self):
        L = self.label
        body = [[escape(r["project"]), *map(escape, translate_recommendation(self.language, r["recommendation"], r["reason"]))]
                for r in self.values["recommendations"]]
        return [L["project"], L["advice"], L["why"]], body, set()


def translate_recommendation(language, recommendation, reason):
    """The recommendation and its reason in the language of the page. English is the text of the SQL."""
    if language == "en":
        return recommendation, reason
    fmt = Formats(language)
    count = lambda text: fmt.number(int(text.replace(",", "")))

    def times(text):
        n = int(text.replace(",", ""))
        return "raz" if n == 1 else f"{fmt.number(n)} razy"

    def rewrite(patterns, text, kind):
        for pattern, template in patterns:
            match = re.fullmatch(pattern, text)
            if match:
                return pattern, template, match.groups()
        raise ValueError(f"No Polish text for the {kind} {text!r}: add its pattern to write_study.py")

    _, template, groups = rewrite(RECOMMENDATIONS_PL, recommendation, "recommendation")
    advice = template.format(*(g.replace("(all shards)", "(wszystkie shardy)") for g in groups))
    pattern, template, groups = rewrite(REASONS_PL, reason, "reason")
    if pattern.startswith("It ran again"):
        failures, passed, month, day = groups
        when = f"{int(day)} {MONTH_NAMES['pl'][MONTH_NAMES['en'].index(month)]}"
        why = template.format(count(failures), times(passed), when)
    elif pattern.startswith("Together"):
        why = template.format(count(groups[0]), times(groups[1]))
    elif pattern.startswith("People"):
        why = template.format(fmt.number(float(groups[0]), 1), fmt.usd(float(groups[1])))
    else:
        why = template.format(*(count(g) for g in groups))
    return advice, why


def _wilson_any(successes, trials):
    """The Wilson interval also below 25 trials, only to show how wide it is in the first study."""
    p = successes / trials
    centre = (p + Z**2 / (2 * trials)) / (1 + Z**2 / trials)
    half = Z * sqrt(p * (1 - p) / trials + Z**2 / (4 * trials**2)) / (1 + Z**2 / trials)
    return centre - half, centre + half


def environment(language):
    fmt = Formats(language)
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(STUDY), undefined=jinja2.StrictUndefined,
                             autoescape=True, trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)
    env.filters.update(num=fmt.number, pct=fmt.share, usd=fmt.usd, dur=fmt.duration, day=fmt.day,
                       short_day=fmt.short_day, month=fmt.month,
                       long_month=fmt.long_month)
    env.filters["words"] = fmt.words
    env.filters["points"] = fmt.points
    env.filters["listing"] = fmt.listing
    env.globals.update(of=fmt.of, interval=fmt.interval)
    return env, fmt


class Tracked(dict):
    """A dict that remembers which keys were read, by the template or by the figures."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.read = set()

    def __getitem__(self, name):
        self.read.add(name)
        return super().__getitem__(name)


def check_fields(language, env, values, fixed):
    """Stop if the text and its figures leave out a field or a fixed number, so that none is there for nothing."""
    source = env.loader.get_source(env, f"study.{language}.html")[0]
    used = meta.find_undeclared_variables(env.parse(source)) | values.read
    unused = sorted(name for name in values if name not in used)
    unused += sorted(f"F.{name}" for name in fixed if name not in fixed.read)
    if unused:
        raise ValueError(f"study.{language}.html does not use {', '.join(unused)}")


# "one" is left out: it is mostly a word like "a", as in "one job", and not a count.
NUMBER_WORDS = {
    "en": r"two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|half|halves|third|thirds|quarter|quarters|"
          r"twice|double|triple|dozen|hundred|hundreds|thousand|thousands",
    "pl": r"dwa|dwie|dwóch|dwoma|trzy|trzech|cztery|czterech|pięć|sześć|siedem|osiem|dziewięć|dziesięć|dziesięciu|"
          r"jedenaście|dwanaście|pół|połowa|połowę|połowy|dwukrotnie|dwa razy|kilka|kilku|sto|tysiąc|tysiące",
}


def _prose(language):
    """The text of the templates in the language, the write-up and the summary of the report, without fields, tags, and
    code."""
    source = "\n".join(path.read_text(encoding="utf-8") for path in sorted(STUDY.glob(f"*.{language}.html")))
    text = re.sub(r"\{\{.*?\}\}|\{%.*?%\}|\{#.*?#\}", " ", source, flags=re.S)
    return re.sub(r"<code>.*?</code>|<pre>.*?</pre>|<[^>]+>|&#?\w+;", " ", text, flags=re.S)


def stray_digits(language):
    """Digits in the text outside the fields. Each one may be a number typed by hand, so they are listed to read."""
    return sorted(set(word.rstrip(".,;:)") for word in re.findall(r"[^\s]*\d[^\s]*", _prose(language))))


def stray_number_words(language):
    """Numbers written as words outside the fields, each with the word after it, so that a test can list them."""
    text = " ".join(_prose(language).split())
    pattern = rf"\b(?:{NUMBER_WORDS[language]})\b(?:\s+[\w-]+)?"
    return sorted(set(match.lower().strip(".,;:()") for match in re.findall(pattern, text, flags=re.I)))


def render(language, data, fixed):
    env, fmt = environment(language)
    # The fixed numbers read before the text, such as the projects without a cost, count as used.
    values, fixed, before = Tracked(data), Tracked(fixed), getattr(fixed, "read", set())
    fixed.read |= before
    doc = Document(language, values, fmt, fixed)
    html = env.get_template(f"study.{language}.html").render(
        ref=doc.ref, figure=doc.figure, table=doc.table, box=doc.box, pending=doc.pending, F=fixed, **values)
    for kind, order in (("fig", FIGURES), ("tab", TABLES)):
        if doc.placed[kind] != order:
            raise ValueError(f"study.{language}.html places {doc.placed[kind]}, but the order is {order}")
    check_fields(language, env, values, fixed)
    charts.check_figures(html)
    return html


def contents(html):
    """The list of sections, from the headings of the second level."""
    return re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', html)


def summary(data, study):
    """The main findings at the top of the report, in English like the report. They come from the same fields as the
    summary of the write-up, so both say the same, and study adds the link to the write-up."""
    env, _ = environment("en")
    return env.get_template("summary.en.html").render(study=study, **data)


def build(gold, analytics, results):
    """The body of the write-up in each language, whether a section still waits for data, and the fields, from which
    summary() writes the main findings of the report."""
    fixed = Tracked(read_fixed())
    data = claims(without_cost(collect(gold, analytics, results), fixed), fixed)
    pages = {language: render(language, data, fixed) for language in LANGUAGES}
    return pages, any("data-pending" in html for html in pages.values()), data
