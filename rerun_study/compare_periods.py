"""Compare the runs from June 1 with the original window, by the rules fixed in issue #78 before reading them.

The original window is September 28 to November 22, 2026, and the new period is June 1 to September 27. A week
belongs to the month of its Monday, so June to August ends on September 6. A difference counts only if both
periods have at least 25 runs behind the share, the 95% Newcombe interval of the difference excludes zero, and the
difference is at least 10 percentage points. The recommendations are compared with a second database built from
the original windows only, with the same code.

PyTorch has its own windows: the original one is July 27 to September 20, and the new one June 1 to July 26. Its
original window covers most of the summer, so it is left out of the comparison of June to August.
"""

import argparse
import math
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ("2026-09-28", "2026-11-23")
NEW = ("2026-06-01", "2026-09-28")
SUMMER = ("2026-06-01", "2026-09-07")
OWN_WINDOWS = {"pytorch/pytorch": {ORIGINAL: ("2026-07-27", "2026-09-21"), NEW: ("2026-06-01", "2026-07-27"), SUMMER: None}}
MIN_RUNS = 25
MIN_DIFFERENCE = 0.10
Z = 1.96


def wilson(successes, total):
    rate = successes / total
    center = (rate + Z * Z / (2 * total)) / (1 + Z * Z / total)
    margin = Z * math.sqrt(rate * (1 - rate) / total + Z * Z / (4 * total * total)) / (1 + Z * Z / total)
    return rate, center - margin, center + margin


def newcombe(first, second):
    """Return the difference of two shares, (successes, total) each, and its 95% interval (Newcombe, method 10)."""
    p1, l1, u1 = wilson(*first)
    p2, l2, u2 = wilson(*second)
    difference = p1 - p2
    return (difference, difference - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2),
            difference + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))


def between(start_end, column):
    start, end = start_end
    return f"{column} >= timestamptz '{start} 00:00:00+00' and {column} < timestamptz '{end} 00:00:00+00'"


def period(start_end, column="created_at", repository="repository"):
    """Return a condition for the period, with the own windows of the projects that have them."""
    others = " and ".join(f"{repository} <> '{name}'" for name in OWN_WINDOWS)
    parts = [f"({others} and {between(start_end, column)})"]
    for name, windows in OWN_WINDOWS.items():
        if windows[start_end]:
            parts.append(f"({repository} = '{name}' and {between(windows[start_end], column)})")
    return "(" + " or ".join(parts) + ")"


def counts(db, where):
    rows = db.execute(f"""
        select repository, count(*) filter (where initially_failed), count(*) filter (where rerun_initial_failure),
            count(*) filter (where recovered)
        from analytics.rerun_run_outcomes
        where {where}
        group by repository
    """).fetchall()
    return {repository: (failed, rerun, green) for repository, failed, rerun, green in rows}


def share(successes, total):
    return f"{successes / total:.1%} ({successes:,} of {total:,})" if total else "–"


def compare(label, new, original, measure):
    print(f"\n### {label}\n")
    print("| Project | New | Original | Difference (95% interval) | Change |")
    print("| --- | --- | --- | --- | --- |")
    for repository in sorted(original):
        if repository not in new:
            reason = "Its original window covers this period" if repository in OWN_WINDOWS else "No new data"
            print(f"| {repository} | – | {share(*measure(original[repository]))} | | {reason} |")
            continue
        a, b = measure(new[repository]), measure(original[repository])
        if a[1] < MIN_RUNS or b[1] < MIN_RUNS:
            print(f"| {repository} | {share(*a)} | {share(*b)} | | Too few runs |")
            continue
        difference, low, high = newcombe(a, b)
        changed = (low > 0 or high < 0) and abs(difference) >= MIN_DIFFERENCE
        print(f"| {repository} | {share(*a)} | {share(*b)} | {difference * 100:+.1f} pp ({low * 100:+.1f} to "
              f"{high * 100:+.1f}) | {'Yes' if changed else 'No'} |")


def recommendations(path):
    with duckdb.connect(str(path), read_only=True) as db:
        return set(db.execute("select repository, recommendation from analytics.rerun_recommendations").fetchall())


def random_failures(db, where):
    # The same jobs as the recommendation: those with a median of at least a minute.
    return db.execute(f"""
        with cases as (
            select c.repository, c.job_name, count(*) as cases
            from analytics.rerun_random_failure_cases as c
            join analytics.rerun_random_failures as j using (repository, workflow_id, job_name)
            join analytics.rerun_run_outcomes as r using (repository, workflow_id, run_id)
            where c.passed and j.median_seconds >= 60 and {where}
            group by all
        )
        select repository, sum(cases)::integer, arg_max(job_name, cases), max(cases)
        from cases
        group by repository
    """).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=ROOT / "data/local/rerun-study.duckdb")
    parser.add_argument("--original-database", type=Path, default=ROOT / "data/local/original-window.duckdb",
                        help="Built by run_rerun_kpis.py from the folders of the original windows only")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        db.execute("set timezone = 'UTC'")
        original, new, summer = counts(db, period(ORIGINAL)), counts(db, period(NEW)), counts(db, period(SUMMER))
        everything = counts(db, "true")
        compare("Is the recovery stable? The new period against the original window", new, original,
                lambda c: (c[2], c[1]))
        compare("June to August against the original window: the rerun rate", summer, original,
                lambda c: (c[1], c[0]))
        compare("June to August against the original window: the recovery", summer, original,
                lambda c: (c[2], c[1]))

        print("\n### Are the jobs that fail at random the same?\n")
        print("| Project | First job in the new period | First job in the original window | Same |")
        print("| --- | --- | --- | --- |")
        before = {row[0]: row[1:] for row in random_failures(db, period(ORIGINAL, "r.created_at", "c.repository"))}
        after = {row[0]: row[1:] for row in random_failures(db, period(NEW, "r.created_at", "c.repository"))}
        for repository in sorted(before.keys() | after.keys()):
            a, b = after.get(repository), before.get(repository)
            cells = [f"{x[1]} ({x[2]} of {x[0]} cases)" if x else "–" for x in (a, b)]
            if not a or not b or a[0] < MIN_RUNS or b[0] < MIN_RUNS:
                same = "Too few cases"
            else:
                same = "Yes" if a[1] == b[1] else "No"
            print(f"| {repository} | {cells[0]} | {cells[1]} | {same} |")

        print("\n### The main results on the original window and on all the data\n")
        print("| Project | Failed runs | Rerun rate | Recovery | Failed runs, all | Rerun rate, all | Recovery, all |")
        print("| --- | ---: | --- | --- | ---: | --- | --- |")
        for repository in sorted(everything):
            o, e = original.get(repository, (0, 0, 0)), everything[repository]
            print(f"| {repository} | {o[0]:,} | {share(o[1], o[0])} | {share(o[2], o[1])} | {e[0]:,} | "
                  f"{share(e[1], e[0])} | {share(e[2], e[1])} |")

    print("\n### Do the recommendations change?\n")
    now, then = recommendations(args.database), recommendations(args.original_database)
    for repository, recommendation in sorted(now - then):
        print(f"- New on all the data: {repository}: {recommendation}")
    for repository, recommendation in sorted(then - now):
        print(f"- Only on the original window: {repository}: {recommendation}")
    if now == then:
        print(f"All {len(now)} recommendations are the same.")


if __name__ == "__main__":
    main()
