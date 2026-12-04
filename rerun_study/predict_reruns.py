"""Check whether the data known when a run fails can tell if a rerun will turn it green."""

import argparse
import math
from pathlib import Path

import duckdb
import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
RUNS = """
    with reruns as (
        select repository, run_id, max(completed_at) as ended_at
        from rerun_input.jobs
        where run_attempt > 1
        group by all
    ),
    failures as (
        select repository, run_id, list(distinct name order by name) as jobs, max(seconds) as seconds
        from rerun_input.failed_jobs
        group by all
    )
    select r.repository, r.created_at, e.ended_at, coalesce(f.jobs, []) as jobs, coalesce(f.seconds, 0) as seconds,
        r.recovered
    from analytics.rerun_run_outcomes as r
    left join reruns as e using (repository, run_id)
    left join failures as f using (repository, run_id)
    where r.rerun_initial_failure
    order by r.repository, r.created_at, r.run_id
"""


def split(runs):
    """Train on the first 70% of runs, without those whose outcome was still unknown when the test period began."""
    runs = sorted(runs, key=lambda run: run["created_at"])
    first_test = len(runs) * 7 // 10
    start = runs[first_test]["created_at"]
    known = [run for run in runs[:first_test] if run["ended_at"] is not None and run["ended_at"] < start]
    return known, runs[first_test:]


def features(run):
    return {
        **{f"job: {name}": 1 for name in run["jobs"]},
        "failed jobs": math.log1p(len(run["jobs"])),
        "longest failed job": math.log1p(run["seconds"] / 60),
    }


def predict(train, test):
    model = make_pipeline(DictVectorizer(), LogisticRegression())
    model.fit([features(run) for run in train], [run["recovered"] for run in train])
    return model.predict_proba([features(run) for run in test])[:, 1]


def interval(groups):
    """Resample the runs of each project and return the 95% interval of the overall mean."""
    random = np.random.default_rng(0)
    sums = sum(random.choice(group, (2000, len(group))).sum(axis=1) for group in groups)
    return np.percentile(sums / sum(map(len, groups)), [2.5, 97.5])


def print_row(name, projects):
    """Compare the model with the simple rule in one or more projects."""
    green, rule, model = (np.concatenate(values) for values in zip(*projects))
    errors = [np.mean((chance - green) ** 2) for chance in (rule, model)]
    low, high = interval([(rule - green) ** 2 - (model - green) ** 2 for green, rule, model in projects])
    enough = len(projects) == 1 and min(green.sum(), (~green).sum()) >= 10
    auc = f"{roc_auc_score(green, model):.2f}" if enough else ""
    skipped = [f"{(chance < 0.5).sum()} ({green[chance < 0.5].sum()} green)" for chance in (rule, model)]
    print(f"| {name} | {len(green)} | {green.mean():.0%} | {errors[0]:.3f} | {errors[1]:.3f} | "
          f"{errors[0] - errors[1]:+.3f} ({low:+.3f} to {high:+.3f}) | {auc} | {skipped[0]} | {skipped[1]} |")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, nargs="?", default=ROOT / "data/local/rerun-study.duckdb")
    args = parser.parse_args()
    with duckdb.connect(str(args.database), read_only=True) as db:
        rows = db.execute(RUNS)
        names = [column[0] for column in rows.description]
        runs = [dict(zip(names, row)) for row in rows.fetchall()]

    results = {}
    for repository in sorted({run["repository"] for run in runs}):
        train, test = split([run for run in runs if run["repository"] == repository])
        green = np.array([run["recovered"] for run in test])
        rule = np.full(len(test), np.mean([run["recovered"] for run in train]))
        results[repository] = green, rule, predict(train, test)

    print("| Project | Test runs | Turned green | Simple rule | Model | Difference (95% interval) | AUC | "
          "Skipped by rule | Skipped by model |")
    print("| --- |" + " ---: |" * 8)
    for repository, project in results.items():
        print_row(repository, [project])
    print_row("All", list(results.values()))


if __name__ == "__main__":
    main()
