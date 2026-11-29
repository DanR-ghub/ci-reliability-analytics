import json
import unittest
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


FIXTURES = Path(__file__).resolve().parents[1] / "data" / "pilot"
PORTFOLIO_REPOS = {
    "typescript.json": "microsoft/TypeScript",
    "guava.json": "google/guava",
    "docker-compose.json": "docker/compose",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def utc_timestamp(value):
    if not value.endswith("Z"):
        raise ValueError(f"Expected a UTC timestamp, got {value!r}")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


class PilotFixtureTests(unittest.TestCase):
    def test_snapshot_contract_and_recovery(self):
        expected_by_file = read_json(FIXTURES / "expected.json")
        self.assertEqual(set(expected_by_file), {*PORTFOLIO_REPOS, "observed.json", "synthetic.json"})
        for filename, expected in expected_by_file.items():
            with self.subTest(fixture=filename):
                snapshot = read_json(FIXTURES / filename)
                if filename in PORTFOLIO_REPOS:
                    self.assertEqual(snapshot["source"]["repository"], PORTFOLIO_REPOS[filename])
                self.check_snapshot(snapshot, expected)

    def check_snapshot(self, snapshot, expected):
        self.assertEqual(set(snapshot), {"schema_version", "source", "runs", "attempts", "jobs"})
        self.assertEqual(snapshot["schema_version"], 1)
        source = snapshot["source"]
        self.assertIn(source["kind"], {"github_actions", "synthetic"})
        allowed_metadata = {"repository", "workflow_path", "workflow_id", "retrieved_on"}
        self.assertEqual(set(source), {"kind", *allowed_metadata} if source["kind"] == "github_actions" else {"kind"})
        runs = {run["run_id"]: run for run in snapshot["runs"]}
        self.assertEqual(len(runs), len(snapshot["runs"]))

        attempts_by_run = defaultdict(dict)
        attempt_starts = {}
        for attempt in snapshot["attempts"]:
            self.assertEqual(set(attempt), {"run_id", "run_attempt", "status", "conclusion", "run_started_at"})
            self.assertEqual(attempt["status"], "completed")
            run_id = attempt["run_id"]
            number = attempt["run_attempt"]
            self.assertIn(run_id, runs)
            self.assertNotIn(number, attempts_by_run[run_id])
            started = utc_timestamp(attempt["run_started_at"])
            self.assertLessEqual(utc_timestamp(runs[run_id]["created_at"]), started)
            attempts_by_run[run_id][number] = attempt["conclusion"]
            attempt_starts[run_id, number] = started

        initially_failed = recovered = 0
        for run_id, run in runs.items():
            self.assertEqual(set(run), {"run_id", "head_sha", "created_at", "latest_attempt"})
            self.assertGreaterEqual(run["latest_attempt"], 1)
            attempts = attempts_by_run[run_id]
            self.assertEqual(sorted(attempts), list(range(1, run["latest_attempt"] + 1)))
            if attempts[1] == "failure":
                initially_failed += 1
                recovered += any(n > 1 and result == "success" for n, result in attempts.items())

        job_keys = set()
        invalid_duration_rows = 0
        rerun_job_rows = Counter(carried_forward=0, started_in_attempt=0, unknown_start=0)
        for job in snapshot["jobs"]:
            self.assertEqual(set(job), {"job_id", "run_id", "run_attempt", "status", "conclusion", "started_at", "completed_at"})
            self.assertEqual(job["status"], "completed")
            attempt_key = (job["run_id"], job["run_attempt"])
            job_key = (*attempt_key, job["job_id"])
            self.assertIn(attempt_key, attempt_starts)
            self.assertNotIn(job_key, job_keys)
            job_keys.add(job_key)
            start, end = job["started_at"], job["completed_at"]
            self.assertEqual(start is None, end is None)
            started = utc_timestamp(start) if start is not None else None
            if started is not None and started > utc_timestamp(end):
                invalid_duration_rows += 1
            if job["run_attempt"] > 1:
                if started is None:
                    rerun_job_rows["unknown_start"] += 1
                elif started < attempt_starts[attempt_key]:
                    rerun_job_rows["carried_forward"] += 1
                else:
                    rerun_job_rows["started_in_attempt"] += 1

        self.assertEqual(
            {
                "runs": len(runs),
                "attempts": len(snapshot["attempts"]),
                "jobs": len(job_keys),
                "invalid_duration_rows": invalid_duration_rows,
                "initially_failed_runs": initially_failed,
                "recovered_runs": recovered,
                "rerun_job_rows": dict(rerun_job_rows),
            },
            expected,
        )
