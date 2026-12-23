"""Calculate which differences in the study still hold after an adjustment for many comparisons.

The families and the method were published in issue #102 on December 23, 2026, before the first calculation. They are
also in docs/analysis/rerun-study-protocol.md, and check_comparisons.py tests the method on invented results.

The comparisons cover the runs created before December 14, 2026. I calculated them once, so new weeks do not change them.
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

import duckdb
import numpy as np

from compare_periods import MIN_DIFFERENCE, newcombe
from compare_rates import compare, compare_months, compare_with, holm, interval
from comparison_weeks import PYTORCH, aligned, enough, month_pairs, read_weeks

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ("family", "project", "first", "second", "first_successes", "first_runs", "second_successes", "second_runs",
           "difference", "standard_error", "p_value", "adjusted_p_value", "holds", "held_before")
# The number of comparisons in each family, as published in issue #102.
FAMILIES = {"rerun-rate-months": 56, "recovery-months": 40, "recovery-new-weeks": 10, "rerun-rate-summer": 9,
            "recovery-summer": 9, "rerun-rate-projects": 45, "recovery-projects": 45, "second-rerun": 9, "bot-reruns": 4}


def apart(a, b):
    """The rule that the study used before: the 95% intervals of the two shares do not overlap."""
    (low_a, high_a), (low_b, high_b) = interval(*a), interval(*b)
    return bool(low_a > high_b or low_b > high_a)


def changed(a, b):
    """The rule of issue #78: the interval of the difference excludes zero, and the difference is at least 10 points."""
    difference, low, high = newcombe(b, a)
    return (low > 0 or high < 0) and abs(difference) >= MIN_DIFFERENCE


def row(family, project, first, second, a, b, result, before):
    """One comparison. `a` and `b` are (successes, runs), and the difference is the second share minus the first."""
    difference, error, p = (float(x) for x in result)
    return dict(zip(COLUMNS, (family, project, first, second, *a, *b, difference, error, p, None, None, before(a, b))))


def between(family, project, first, second, runs_a, green_a, runs_b, green_b, before=apart):
    """Compare two groups, given as runs and successes by week."""
    (a, b), (x, y) = aligned(runs_a, runs_b), aligned(green_a, green_b)
    return row(family, project, first, second, (int(x.sum()), int(a.sum())), (int(y.sum()), int(b.sum())),
               compare(y, b, x, a), before)


def comparisons(runs, green):
    """Return every comparison of the nine families, without the adjustment."""
    (all_runs, month_runs, period_runs, group_runs), (all_green, month_green, period_green, group_green) = runs, green
    rows = []
    for measure in all_runs:
        name = measure.replace(" ", "-")
        for project, weeks in month_runs[measure].items():
            names = sorted({m for m, _ in weeks})
            month, n = np.array([names.index(m) for m, _ in weeks]), np.array([n for _, n in weeks])
            k = np.array([k for _, k in month_green[measure][project]])
            total, success = np.bincount(month, n).astype(int), np.bincount(month, k).astype(int)
            pairs = month_pairs(names, total)
            for (i, j), result in zip(pairs, compare_months(k, n, month, pairs) if pairs else []):
                rows.append(row(f"{name}-months", project, names[i], names[j], (int(success[i]), int(total[i])),
                                (int(success[j]), int(total[j])), result, apart))
        projects = sorted(all_runs[measure])
        rows += [between(f"{name}-projects", "", a, b, all_runs[measure][a], all_green[measure][a],
                         all_runs[measure][b], all_green[measure][b])
                 for i, a in enumerate(projects) for b in projects[i + 1:]]
    for measure, period, family in (
            ("recovery", "new", "recovery-new-weeks"), ("rerun rate", "summer", "rerun-rate-summer"),
            ("recovery", "summer", "recovery-summer")):
        for project, original in period_runs[measure, "original"].items():
            other = period_runs[measure, period].get(project, {})
            if enough(original, other):
                rows.append(between(family, project, "original window", f"{period} weeks", original,
                                    period_green[measure, "original"][project], other,
                                    period_green[measure, period][project], changed))
    for project, second in group_runs["second"].items():
        people, bots = (sum(group_runs[g].get(project, {}).values()) for g in ("person", "bot"))
        if enough(second) and people > bots:
            rows.append(between("second-rerun", project, "first rerun", "second rerun", group_runs["first"][project],
                                group_green["first"][project], second, group_green["second"][project]))
    weeks = sorted(group_runs["all bots"][PYTORCH])
    n, k = (np.array([g["all bots"][PYTORCH][w] for w in weeks]) for g in (group_runs, group_green))
    rows.append(row("bot-reruns", PYTORCH, "50%", "reruns by bots", (None, None), (int(k.sum()), int(n.sum())),
                    compare_with(k, n, 0.5), lambda _, bots: bool(interval(*bots)[1] < 0.5)))
    for project, first, second in (
            (PYTORCH, "builds", "tests"), (PYTORCH, "person", "bot"), ("apache/airflow", "person", "bot")):
        rows.append(between("bot-reruns", project, first, second, group_runs[first][project],
                            group_green[first][project], group_runs[second][project], group_green[second][project]))
    return rows


def adjust(rows):
    """Adjust the p-values inside each family."""
    for family in dict.fromkeys(r["family"] for r in rows):
        members = [r for r in rows if r["family"] == family]
        for member, p in zip(members, holm([r["p_value"] for r in members])):
            member["adjusted_p_value"], member["holds"] = float(p), bool(p < 0.05)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=ROOT / "data/local/rerun-study.duckdb")
    parser.add_argument("--output", type=Path, default=ROOT / "dbt/seeds/rate_comparisons.csv")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        rows = adjust(comparisons(read_weeks(db), read_weeks(db, successes=True)))
    if (count := Counter(r["family"] for r in rows)) != FAMILIES:
        raise SystemExit(f"The families are not the published ones: {dict(count)}")
    with args.output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    print("| Family | Comparisons | Held before | Hold after the adjustment |\n| --- | ---: | ---: | ---: |")
    for family in FAMILIES:
        members = [r for r in rows if r["family"] == family]
        before, now = (sum(r[column] for r in members) for column in ("held_before", "holds"))
        print(f"| {family} | {len(members)} | {before} | {now} |")


if __name__ == "__main__":
    main()
