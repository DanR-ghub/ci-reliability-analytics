"""Read the weeks behind every comparison that the study makes, so that the calculation and its test use the same ones."""

from collections import defaultdict

import numpy as np

from compare_periods import MIN_RUNS, NEW, ORIGINAL, SUMMER, period

PYTORCH = "pytorch/pytorch"
END = "timestamptz '2026-12-14 00:00:00+00'"
# December was not complete at the end, so its weeks are left out of the months, also when newer data has all of them.
PARTIAL_MONTH = "2026-12"
WEEK = "date_trunc('week', {}created_at)::date"
# A week belongs to the month of its Thursday.
MONTH = "strftime(date_trunc('week', created_at) + interval 3 day, '%Y-%m')"
# What each measure counts, and which of these runs are a success.
MEASURES = {"rerun rate": ("initially_failed", "rerun_initial_failure"), "recovery": ("rerun_initial_failure", "recovered")}


def read_weeks(db, successes=False):
    """Return the runs of each week, by project, for every comparison, or only the ones that succeeded.

    For the rerun rate, the runs are failed runs, and success is a rerun. For the recovery, the runs are failed runs
    that were rerun, and success is a green rerun. Without `successes`, the function does not read any result.
    """
    db.execute("set timezone = 'UTC'")
    everything, months, periods = {}, {}, {}
    for measure, (column, success) in MEASURES.items():
        number = f"count(*) filter (where {success})" if successes else "count(*)"
        weeks = defaultdict(dict)
        for repository, week, month, runs in db.execute(f"""
                select repository, {WEEK.format('')}, {MONTH}, {number} from analytics.rerun_run_outcomes
                where {column} and created_at < {END} group by all order by all""").fetchall():
            weeks[repository][week] = (month, runs)
        everything[measure] = {r: {w: n for w, (_, n) in v.items()} for r, v in weeks.items()}
        months[measure] = {r: [(m, n) for m, n in v.values() if m != PARTIAL_MONTH] for r, v in weeks.items()}
        for name, span in (("new", NEW), ("summer", SUMMER), ("original", ORIGINAL)):
            found = defaultdict(dict)
            for repository, week, runs in db.execute(f"""
                    select repository, {WEEK.format('')}, {number} from analytics.rerun_run_outcomes
                    where {column} and {period(span)} group by all order by all""").fetchall():
                found[repository][week] = runs
            periods[measure, name] = found
    number = "count(*) filter (where a.conclusion = 'success')" if successes else "count(*)"
    groups = {}
    for name, rule in {
            "first": "rerun_number = 1",
            "second": "rerun_number = 2 and previous_conclusion = 'failure'",
            "person": "rerun_number = 1 and not by_bot",
            "bot": "rerun_number = 1 and by_bot",
            "all bots": "by_bot",
            "builds": "rerun_number = 1 and by_bot and build and not test",
            "tests": "rerun_number = 1 and by_bot and test and not build"}.items():
        found = defaultdict(dict)
        for repository, week, runs in db.execute(f"""
                with failed as (
                    select repository, run_id, bool_or(name like '%/ build%') as build,
                        bool_or(name like '%/ test%') as test
                    from staging.stg_rerun__failed_jobs group by all)
                select a.repository, {WEEK.format('o.')}, {number} from analytics.reruns_after_failure as a
                join analytics.rerun_run_outcomes as o using (repository, workflow_id, run_id)
                left join failed as f on f.repository = a.repository and f.run_id = a.run_id
                where o.created_at < {END} and {rule} group by all order by all""").fetchall():
            found[repository][week] = runs
        groups[name] = found
    return everything, months, periods, groups


def aligned(a, b):
    """Two groups over the same weeks, with 0 runs where one of them has none."""
    weeks = sorted(a.keys() | b.keys())
    return np.array([a.get(w, 0) for w in weeks]), np.array([b.get(w, 0) for w in weeks])


def enough(*groups):
    return all(sum(g.values()) >= MIN_RUNS for g in groups)


def month_pairs(names, total):
    """Pairs of months in a row with enough runs each."""
    number = [int(n[:4]) * 12 + int(n[5:]) for n in names]
    return [(i, i + 1) for i in range(len(names) - 1)
            if number[i + 1] == number[i] + 1 and min(total[i], total[i + 1]) >= MIN_RUNS]
