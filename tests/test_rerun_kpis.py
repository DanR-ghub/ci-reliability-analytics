import gzip
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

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
            listed_conclusion=None, status="completed", created_at=START):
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
                         "status": "completed", "conclusion": conclusion}, "jobs": []}
            for number, started_at, conclusion in zip(numbers, starts, conclusions, strict=True)
        ]
        data["histories"].append({"run": run, "attempts": rows})


class RerunKpisTests(unittest.TestCase):
    def test_workflow_counts_rates_and_coverage_against_independent_sql(self):
        examples = snapshot(1)
        add_run(examples, 1, ["failure"])
        add_run(examples, 2, ["failure", "failure", "success", "success"])
        add_run(examples, 3, ["failure", "failure"])
        add_run(examples, 4, ["cancelled", "success"])
        add_run(examples, 5, ["failure", "cancelled"])
        add_run(examples, 6, ["failure", "success"], starts=[START, CUTOFF])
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
        add_run(no_failures, 1, ["success"])
        add_run(no_reruns, 1, ["failure"])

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
