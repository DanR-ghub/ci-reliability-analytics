"""Test the method of compare_rates.py on invented results before using it on the real ones.

The number of runs in each week is real, and the results are drawn at random. Without a real difference, every
difference that the method confirms is a false alarm, and at most 5% of the invented studies should have one in each
family. `alike` says how much the runs of the same week share their luck: 0 means not at all.

The script reads only how many runs each week has, never how many of them recovered. It prints the numbers that the
protocol gives.
"""

import argparse
from collections import defaultdict
from pathlib import Path

import duckdb
import numpy as np

from compare_rates import compare, compare_months, compare_with, holm, interval, times_fewer_runs
from comparison_weeks import PYTORCH, aligned, enough, month_pairs, read_weeks

ROOT = Path(__file__).resolve().parents[1]
# Invented average shares, near the middle of what CI projects usually show.
RATES = {"rerun rate": 0.25, "recovery": 0.75}


def luck(random, rate, alike, shape):
    """The chance of success in each week."""
    if not alike:
        return np.full(shape, rate)
    scale = (1 - alike) / alike
    return random.beta(rate * scale, (1 - rate) * scale, shape)


def draw(random, rate, alike, studies, *groups, difference=0):
    """Draw the successes of groups that share the luck of each week. The first group can differ from the others."""
    chance = luck(random, rate, alike, (studies, len(groups[0])))
    return [random.binomial(runs, np.clip(chance + (0 if i else difference), 0, 1)) for i, runs in enumerate(groups)]


def draw_apart(random, rate, alike, studies, *groups, difference=0):
    """Draw the successes of groups that each have their own luck in the same weeks, which is harder for the method."""
    return [draw(random, rate, alike, studies, runs, difference=0 if i else difference)[0]
            for i, runs in enumerate(groups)]


def families(counts, random, alike, studies, difference=0):
    """Yield each family with the p-values of its comparisons, one row for each invented study.

    With a difference, one side of every comparison is really higher or lower: every second month or project.
    """
    everything, months, periods, groups = counts
    for measure, rate in RATES.items():
        found, change = [], difference if rate < 0.5 else -difference
        for weeks in months[measure].values():
            names = sorted({m for m, _ in weeks})
            month, runs = np.array([names.index(m) for m, _ in weeks]), np.array([n for _, n in weeks])
            pairs = month_pairs(names, np.bincount(month, runs))
            if pairs:
                chance = np.clip(luck(random, rate, alike, (studies, len(runs))) + change * (month % 2), 0, 1)
                found += [p for *_, p in compare_months(random.binomial(runs, chance), runs, month, pairs)]
        yield f"{measure}, month to month", found
    for measure, name in (("recovery", "new"), ("rerun rate", "summer"), ("recovery", "summer")):
        found, change = [], difference if measure == "rerun rate" else -difference
        for repository, before in periods[measure, "original"].items():
            after = periods[measure, name].get(repository, {})
            if not enough(before, after):
                continue
            a, b = aligned(after, before)
            x, y = draw(random, RATES[measure], alike, studies, a, b, difference=change)
            found.append(compare(x, a, y, b)[2])
        yield f"{measure}, {name} weeks and the original window", found
    for measure, rate in RATES.items():
        projects = sorted(everything[measure])
        weeks = sorted(set().union(*everything[measure].values()))
        runs = {r: np.array([everything[measure][r].get(w, 0) for w in weeks]) for r in projects}
        change = difference if rate < 0.5 else -difference
        drawn = {r: draw(random, rate, alike, studies, runs[r], difference=change * (i % 2))[0]
                 for i, r in enumerate(projects)}
        yield f"{measure}, between projects", [
            compare(drawn[a], runs[a], drawn[b], runs[b])[2]
            for i, a in enumerate(projects) for j, b in enumerate(projects[:i]) if not difference or (i - j) % 2]
    # Both groups come from the same weeks. They can share the luck of a week or not, so both cases are tested.
    for how, pick in (("shared luck", draw), ("own luck", draw_apart)):
        found = []
        for repository, second in groups["second"].items():
            people, bots = (sum(groups[g].get(repository, {}).values()) for g in ("person", "bot"))
            if enough(second) and people > bots:
                a, b = aligned(second, groups["first"][repository])
                x, y = pick(random, 0.75, alike, studies, a, b, difference=-difference)
                found.append(compare(x, a, y, b)[2])
        yield f"second and first rerun, {how}", found
        runs = np.array(list(groups["all bots"][PYTORCH].values()))
        found = [compare_with(*draw(random, 0.5, alike, studies, runs, difference=-difference), runs, 0.5)[2]]
        for one, other, repository in (
                ("builds", "tests", PYTORCH), ("person", "bot", PYTORCH), ("person", "bot", "apache/airflow")):
            a, b = aligned(groups[one][repository], groups[other][repository])
            x, y = pick(random, 0.5, alike, studies, a, b, difference=-difference)
            found.append(compare(x, a, y, b)[2])
        yield f"reruns by bots, {how}", found


def coverage(counts, random, alike, studies):
    """How often the interval of the recovery holds the true share: now and with fewer runs, by project."""
    now, wider = [], []
    for weeks in counts[0]["recovery"].values():
        runs = np.array(list(weeks.values()))
        (green,) = draw(random, RATES["recovery"], alike, studies, runs)
        for kept, fewer in ((now, 1), (wider, times_fewer_runs(green, runs))):
            low, high = interval(green.sum(-1), runs.sum(), fewer)
            kept.append(((low <= RATES["recovery"]) & (RATES["recovery"] <= high)).mean())
    return np.mean(now), np.mean(wider)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=ROOT / "data/local/rerun-study.duckdb")
    parser.add_argument("--studies", type=int, default=2_000)
    parser.add_argument("--alike", type=float, nargs="+", default=[0, 0.02, 0.05, 0.15])
    parser.add_argument("--difference", type=float, default=0,
                        help="give every comparison a real difference, such as 0.2, and print how many are confirmed")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        counts = read_weeks(db)
    table = defaultdict(list)
    for alike in args.alike:
        random = np.random.default_rng(20261223)
        for name, p in families(counts, random, alike, args.studies, args.difference):
            confirmed = holm(np.stack(p, -1)) < 0.05
            table[f"{name} ({len(p)})"].append(confirmed.mean() if args.difference else confirmed.any(-1).mean())
        if args.difference:
            continue
        for name, value in zip(("interval holds the true share, now", "interval holds the true share, fewer runs"),
                               coverage(counts, random, alike, args.studies)):
            table[name].append(value)
    print("| Family and its comparisons |", " | ".join(f"alike {a:g}" for a in args.alike), "|")
    print("| --- |", " | ".join("---:" for _ in args.alike), "|")
    for name, values in table.items():
        print(f"| {name} |", " | ".join(f"{v:.1%}" for v in values), "|")


if __name__ == "__main__":
    main()
