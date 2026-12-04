import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "rerun_study"))

from capture_data import PatientActions, draw_sample, read_attempts, rerun_attempts_after_failure, resume
from check_data import review
from github_actions_api import GitHubActions
from ingest_github import parse_utc

CUTOFF = parse_utc("2026-11-30T00:00:00Z")


def attempt(number, conclusion, started="2026-11-01T10:00:00Z"):
    return {"id": 7, "workflow_id": 1, "run_attempt": number, "status": "completed",
            "conclusion": conclusion, "run_started_at": started}


class FakeActions:
    def __init__(self, *earlier):
        self.earlier = {item["run_attempt"]: item for item in earlier}

    def attempt(self, source, run_id, number):
        if number not in self.earlier:
            raise RuntimeError("GitHub API request failed (HTTP 404)")
        return self.earlier[number]


class RerunStudyTests(unittest.TestCase):
    def test_selects_reruns_of_failed_runs_before_the_cutoff(self):
        api = FakeActions(attempt(1, "failure"), attempt(2, "failure"))
        rows = read_attempts(api, "source", attempt(3, "success", "2026-11-30T00:00:00Z"))
        self.assertEqual([row["run_attempt"] for row in rows], [1, 2, 3])
        self.assertEqual(rerun_attempts_after_failure(rows, CUTOFF), [2])

    def test_ignores_reruns_when_the_first_attempt_did_not_fail(self):
        rows = read_attempts(FakeActions(attempt(1, "action_required")), "source", attempt(2, "success"))
        self.assertEqual(rerun_attempts_after_failure(rows, CUTOFF), [])

    def test_keeps_an_unavailable_first_attempt_visible_as_a_gap(self):
        rows = read_attempts(FakeActions(), "source", attempt(2, "success"))
        self.assertEqual([row["run_attempt"] for row in rows], [2])
        self.assertEqual(rerun_attempts_after_failure(rows, CUTOFF), [])

    def test_draws_the_same_sample_from_any_listing_order(self):
        runs = range(3000)
        sample = draw_sample("pytorch", runs, 1000)
        self.assertEqual(len(sample), 1000)
        self.assertEqual(sample, draw_sample("pytorch", reversed(runs), 1000))
        self.assertEqual(draw_sample("moby", runs, None), set(runs))

    def test_resumes_without_reading_saved_keys_again(self):
        reads = []

        def read(key):
            reads.append(key)
            return key * 2

        with TemporaryDirectory() as folder:
            path = Path(folder) / "checkpoint.jsonl"
            resume(path, [(1,), (2,)], read)
            self.assertEqual(resume(path, [(1,), (2,), (3,)], read), {(1,): 2, (2,): 4, (3,): 6})
        self.assertEqual(sorted(reads), [1, 2, 3])

    def test_review_flags_small_samples_bots_and_missing_days(self):
        failed = {"id": 1, "run_attempt": 1, "conclusion": "failure", "run_started_at": "2026-11-02T10:00:00Z"}
        rerun = {**failed, "run_attempt": 2, "by_bot": True}
        snapshot = {
            "window": {"start": "2026-11-02T00:00:00Z", "end": "2026-11-04T00:00:00Z",
                       "attempt_start_cutoff": "2026-11-11T00:00:00Z"},
            "enumerations": {"after": {"runs": [{"created_at": "2026-11-02T10:00:00Z"}]}},
            "histories": [{"attempts": [{"attempt": failed}, {"attempt": rerun}]}],
        }
        self.assertEqual(review(snapshot), {"runs": 1, "failed": 1, "rerun": 1, "by_bot": 1, "notes": [
            "small sample", "mostly bots", "1 weekdays without runs"]})

    def test_waits_for_the_rate_limit_and_server_errors(self):
        waits = []
        answers = [RuntimeError("failed (HTTP 403; server wait is 900 seconds)"),
                   RuntimeError("failed (HTTP 502)"), ({}, "")]
        with patch.object(GitHubActions, "get", side_effect=answers):
            self.assertEqual(PatientActions(sleep=waits.append).get("url"), ({}, ""))
        self.assertEqual(waits, [905, 30])


if __name__ == "__main__":
    unittest.main()
