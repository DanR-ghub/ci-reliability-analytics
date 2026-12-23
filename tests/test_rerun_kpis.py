import gzip
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "rerun_study")]

from compare_rates import interval, times_fewer_runs
from run_rerun_kpis import build_kpis


START = "2026-10-26T00:00:00Z"
END = "2026-11-23T00:00:00Z"
CUTOFF = "2026-11-30T00:00:00Z"


def snapshot(workflow_id):
    return {
        "schema_version": 1, "repository": "training/example", "workflow_id": workflow_id,
        "window": {"start": START, "end": END, "attempt_start_cutoff": CUTOFF},
        "enumerations": {"after": {"runs": []}}, "histories": [],
    }


def add_run(data, run_id, conclusions, *, starts=None, numbers=None, latest=None,
            listed_conclusion=None, status="completed", created_at=START, job_listings=None):
    starts = [START] * len(conclusions) if starts is None else starts
    numbers = range(1, len(conclusions) + 1) if numbers is None else numbers
    run = {
        "id": run_id, "workflow_id": data["workflow_id"], "created_at": created_at, "status": status,
        "conclusion": listed_conclusion or (conclusions[-1] if conclusions else None),
        "run_attempt": latest if latest is not None else len(conclusions),
    }
    data["enumerations"]["after"]["runs"].append(run)
    if conclusions:
        rows = [
            {"attempt": {"id": run_id, "run_attempt": number, "run_started_at": started_at,
                         "status": "completed", "conclusion": conclusion},
             "jobs": (job_listings or {}).get(number, [])}
            for number, started_at, conclusion in zip(numbers, starts, conclusions, strict=True)
        ]
        data["histories"].append({"run": run, "attempts": rows})


def job(job_id, started_at, completed_at, *, run_id=2, status="completed", conclusion="success"):
    return {"id": job_id, "run_id": run_id, "started_at": started_at, "completed_at": completed_at,
            "status": status, "conclusion": conclusion}


def week(start, end, cutoff):
    data = snapshot(5)
    data["window"] = {"start": start, "end": end, "attempt_start_cutoff": cutoff}
    return data


def build_weeks(directory, weeks):
    inputs = []
    for number, data in enumerate(weeks):
        path = Path(directory) / f"week-{number}.json.gz"
        path.write_bytes(gzip.compress(json.dumps(data).encode()))
        inputs.append(path)
    output = Path(directory) / "weeks.duckdb"
    build_kpis(inputs, output)
    return output


class RerunKpisTests(unittest.TestCase):
    def test_each_run_counts_reruns_until_the_cutoff_of_its_own_week(self):
        first = week("2026-10-26T00:00:00Z", "2026-11-02T00:00:00Z", "2026-11-09T00:00:00Z")
        second = week("2026-11-02T00:00:00Z", "2026-11-09T00:00:00Z", "2026-11-16T00:00:00Z")
        # Both reruns start on November 10: after the cutoff of the first week, before the cutoff of the second.
        add_run(first, 1, ["failure", "success"], created_at="2026-10-27T00:00:00Z",
                starts=["2026-10-27T00:00:00Z", "2026-11-10T00:00:00Z"])
        add_run(second, 2, ["failure", "success"], created_at="2026-11-03T00:00:00Z",
                starts=["2026-11-03T00:00:00Z", "2026-11-10T00:00:00Z"])
        with TemporaryDirectory() as directory:
            output = build_weeks(directory, [first, second])
            with duckdb.connect(str(output), read_only=True) as db:
                db.execute("set timezone = 'UTC'")
                outcomes = db.execute("""
                    select run_id, initially_failed, rerun_initial_failure, recovered
                    from analytics.rerun_run_outcomes order by run_id
                """).fetchall()
                self.assertEqual(outcomes, [(1, True, False, False), (2, True, True, True)])
                period = db.execute("""
                    select strftime(window_start, '%Y-%m-%d'), strftime(window_end, '%Y-%m-%d'),
                           initially_failed_runs, rerun_initial_failures, recovered_runs
                    from analytics.rerun_workflow_kpis
                """).fetchall()
                self.assertEqual(period, [("2026-10-26", "2026-11-09", 2, 1, 1)])

    def test_weeks_with_a_gap_between_them_are_refused(self):
        first = week("2026-10-26T00:00:00Z", "2026-11-02T00:00:00Z", "2026-11-09T00:00:00Z")
        later = week("2026-11-09T00:00:00Z", "2026-11-16T00:00:00Z", "2026-11-23T00:00:00Z")
        add_run(first, 1, ["success"], created_at="2026-10-27T00:00:00Z")
        add_run(later, 2, ["success"], created_at="2026-11-10T00:00:00Z")
        with TemporaryDirectory() as directory, self.assertRaises(subprocess.CalledProcessError):
            build_weeks(directory, [first, later])

    def test_workflow_counts_rates_and_coverage_against_independent_sql(self):
        examples = snapshot(1)
        add_run(examples, 1, ["failure"])
        second = "2026-10-27T00:00:00Z"
        ten_seconds = "2026-10-27T00:00:10Z"
        third = "2026-11-29T23:59:55Z"
        carried_end = "2026-10-26T00:00:30Z"
        job_listings = {
            1: [job(90, START, carried_end)],
            2: [
                job(201, second, ten_seconds),
                job(202, second, "2026-10-27T00:00:20Z"),
                job(203, START, carried_end),
                job(204, None, ten_seconds),
                job(205, second, None),
                job(206, second, ten_seconds, conclusion="skipped"),
                job(207, second, second),
                job(208, second, START),
                job(209, "2026-10-25T23:59:59Z", START),
                job(210, second, ten_seconds, status="in_progress"),
            ],
            3: [job(211, third, "2026-11-30T00:00:10Z")],
            4: None,
        }
        add_run(examples, 2, ["failure", "failure", "success", "success"],
                starts=[START, second, third, "2026-11-29T23:59:56Z"], job_listings=job_listings)
        add_run(examples, 3, ["failure", "failure"])
        add_run(examples, 4, ["cancelled", "success"])
        add_run(examples, 5, ["failure", "cancelled"])
        add_run(examples, 6, ["failure", "success"], starts=[START, CUTOFF],
                job_listings={2: [job(212, CUTOFF, "2026-11-30T00:00:10Z", run_id=6)]})
        add_run(examples, 7, ["failure"], starts=[CUTOFF])
        add_run(examples, 8, ["failure", "success"], numbers=[1, 3], latest=3)
        add_run(examples, 9, ["failure", "success"], starts=[START, None])
        add_run(examples, 10, [], latest=1, status="in_progress")
        add_run(examples, 11, ["failure", None])
        add_run(examples, 12, ["failure"], listed_conclusion="success")
        add_run(examples, 13, ["failure", "success"], numbers=[1, 1], latest=2)
        add_run(examples, 14, ["failure"], created_at=END)
        add_run(examples, 15, [], latest=1, listed_conclusion="failure")
        add_run(examples, 16, ["failure", "success"], starts=["2026-10-27T00:00:00Z", START])
        add_run(examples, 17, ["failure"], starts=["2026-10-25T23:59:59Z"])

        no_failures, no_reruns, empty = [snapshot(workflow) for workflow in (2, 3, 4)]
        # GitHub never gives two runs the same ID, and the report tables use the ID as the key of a run.
        add_run(no_failures, 101, ["success"])
        add_run(no_reruns, 102, ["failure"])

        actual = ROOT / "data/cohorts/typescript-ci-2026-10-26--2026-11-23.json.gz"
        with TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = [actual]
            for source in (examples, no_failures, no_reruns, empty):
                path = root / f"{source['workflow_id']}.json.gz"
                with gzip.open(path, "wt", encoding="utf-8") as file:
                    json.dump(source, file)
                inputs.append(path)
            output = root / "metrics.duckdb"
            build_kpis(inputs, output)
            with duckdb.connect(str(output), read_only=True) as db:
                cursor = db.execute("""
                    select workflow_id, observed_runs, eligible_runs, excluded_runs, unresolved_runs,
                           initially_failed_runs, rerun_initial_failures, recovered_runs,
                           rerun_rate_after_initial_failure, recovery_rate_after_initial_failure,
                           recovery_rate_among_rerun_initial_failures
                    from analytics.rerun_workflow_kpis
                """)
                totals = {workflow: values for workflow, *values in cursor.fetchall()}
                self.assertEqual(totals[1], [16, 6, 10, 9, 5, 3, 1, 3 / 5, 1 / 5, 1 / 3])
                self.assertEqual(totals[2], [1, 1, 0, 0, 0, 0, 0, None, None, None])
                self.assertEqual(totals[3], [1, 1, 0, 0, 1, 0, 0, 0.0, 0.0, None])
                self.assertEqual(totals[4], [0, 0, 0, 0, 0, 0, 0, None, None, None])
                self.assertEqual(totals[73], [1578, 1578, 0, 0, 404, 10, 9, 10 / 404, 9 / 404, 9 / 10])

                coverage = db.execute("""
                    select not_completed_runs, incomplete_history_runs, first_attempt_at_or_after_cutoff_runs,
                           unresolved_timing_runs, unresolved_outcome_runs, non_failure_first_conclusions
                    from analytics.rerun_workflow_kpis where workflow_id = 1
                """).fetchone()
                self.assertEqual(coverage[:5], (1, 3, 1, 3, 2))
                self.assertEqual(json.loads(coverage[5]), {"cancelled": 1})

                eligible = db.execute("""
                    select run_id, initially_failed, rerun_initial_failure, recovered
                    from analytics.rerun_run_outcomes where workflow_id = 1 and eligibility = 'eligible'
                    order by run_id
                """).fetchall()
                self.assertEqual(eligible, [
                    (1, True, False, False), (2, True, True, True), (3, True, True, False),
                    (4, False, False, False), (5, True, True, False), (6, True, False, False),
                ])
                self.assert_job_times(db)

    def assert_job_times(self, db):
        rows = db.execute("""
            select job_id, start_attribution, duration_exclusion, job_execution_seconds
            from analytics.rerun_job_outcomes where workflow_id = 1 order by job_id
        """).fetchall()
        self.assertEqual(rows, [
            (201, "started_in_attempt", None, 10),
            (202, "started_in_attempt", None, 20),
            (203, "carried_forward", "carried_forward", None),
            (204, "unknown", "unknown", None),
            (205, "started_in_attempt", "missing_end", None),
            (206, "started_in_attempt", "ineligible_conclusion", None),
            (207, "started_in_attempt", "nonpositive_duration", None),
            (208, "started_in_attempt", "nonpositive_duration", None),
            (209, "unknown", "unknown", None),
            (210, "started_in_attempt", "nonterminal_status", None),
            (211, "started_in_attempt", None, 15),
        ])
        rows = db.execute("""
            select workflow_id, qualifying_rerun_attempts, rerun_attempts_with_listing,
                rerun_attempts_missing_listing, rerun_attempts_with_empty_listing, job_rows,
                rows_with_both_timestamps, eligible_job_rows, excluded_job_rows, job_execution_seconds,
                rerun_attempts_after_initial_failure, eligible_job_rows_after_initial_failure,
                job_execution_seconds_after_initial_failure
            from analytics.rerun_workflow_job_time where workflow_id in (1, 4, 73)
            order by workflow_id
        """).fetchall()
        self.assertEqual(rows, [
            (1, 6, 5, 1, 3, 11, 9, 3, 8, 45, 5, 3, 45),
            (4, 0, 0, 0, 0, 0, 0, 0, 0, None, 0, 0, None),
            (73, 123, 123, 0, 0, 3435, 3435, 3014, 421, 1843712, 10, 38, 20669),
        ])
        self.assertEqual(db.execute("""
            select job_id, job_execution_seconds from analytics.rerun_job_outcomes
            where workflow_id = 73 and run_id = 40925931093 and run_attempt = 3
                and job_execution_seconds is not null
            order by job_id
        """).fetchall(), [(129418773769, 71), (129419489308, 4)])

    def test_intervals_match_the_python_formula(self):
        green, runs = np.array([1, 7, 2, 8]), np.array([8, 9, 8, 8])
        example, run_id = snapshot(1), 0
        for week_number, day in enumerate(("2026-10-27", "2026-11-03", "2026-11-10", "2026-11-17")):
            for number in range(runs[week_number]):
                run_id += 1
                created_at = f"{day}T00:00:00Z"
                add_run(example, run_id, ["failure", "success" if number < green[week_number] else "failure"],
                        created_at=created_at, starts=[created_at] * 2)
        with TemporaryDirectory() as directory:
            with duckdb.connect(str(build_weeks(directory, [example])), read_only=True) as db:
                found = db.execute("""
                    select share, weeks, runs, successes, times_fewer_runs, low, high
                    from analytics.rerun_rate_intervals order by share desc
                """).fetchall()
        fewer = float(times_fewer_runs(green, runs))
        self.assertGreater(fewer, 3)
        self.assertEqual(["recovery", "first rerun"], [row[0] for row in found])
        for row in found:
            with self.subTest(row[0]):
                self.assertEqual((4, 33, 18), row[1:4])
                np.testing.assert_allclose(row[4:], (fewer, *interval(18, 33, fewer)), rtol=1e-4)

    def test_starters_second_reruns_costs_and_jobs(self):
        second, third = "2026-10-27T00:00:00Z", "2026-10-28T00:00:00Z"

        def named(job_id, start, end, name, label):
            return {**job(job_id, start, end, run_id=1), "name": name, "labels": [label]}

        example = snapshot(1)
        add_run(example, 1, ["failure", "failure", "success"], starts=[START, second, third], job_listings={
            2: [named(1, START, "2026-10-26T00:01:00Z", "lint", "ubuntu-latest"),
                named(2, second, "2026-10-27T00:01:01Z", "test", "windows-2025-vs2026") | {"conclusion": "failure"}],
            3: [named(3, third, "2026-10-28T00:10:00Z", "test", "example-ubuntu-16-core-arm"),
                named(4, third, "2026-10-28T00:10:00Z", "gpu", "own-machine"),
                named(5, third, "2026-10-28T00:10:00Z", "docs", "ubuntu-latest-8core")],
        })
        add_run(example, 2, ["failure", "success"], starts=[START, second])
        for history, bots in zip(example["histories"], ([False, False, True], [False, True]), strict=True):
            for item, by_bot in zip(history["attempts"], bots, strict=True):
                item["attempt"]["by_bot"] = by_bot

        with TemporaryDirectory() as directory:
            path = Path(directory) / "example.json.gz"
            path.write_bytes(gzip.compress(json.dumps(example).encode()))
            output = Path(directory) / "result.duckdb"
            build_kpis([path], output)
            with duckdb.connect(str(output), read_only=True) as db:
                def rows(columns, table):
                    return db.execute(f"select {columns} from analytics.{table} order by 1").fetchall()

                self.assertEqual([("bot", 1, 1), ("person", 1, 1)],
                                 rows("started_by, rerun_runs, recovered_runs", "rerun_recovery_by_starter"))
                self.assertEqual([(1, 2, 1), (2, 1, 1)],
                                 rows("rerun_number, reruns, successful_reruns", "rerun_success_by_number"))
                self.assertEqual([(2, 2, 0.02), (3, 10, 0.26), (4, 10, None), (5, 10, 0.22)],
                                 rows("job_id, billed_minutes, usd::double", "rerun_job_costs"))
                self.assertEqual([("test", 1, 1)],
                                 rows("job_name, repeated_in, partial_reruns", "rerun_repeated_jobs"))
                self.assertEqual([("test", 1, 1)],
                                 rows("job_name, failures_run_again, random_failures", "rerun_random_failures"))
