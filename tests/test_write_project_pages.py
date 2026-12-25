"""Tests for the reasons on the project pages why a job or a test gets no recommendation."""

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import write_project_pages as pages  # noqa: E402

START, END = datetime(2026, 6, 1, tzinfo=timezone.utc), datetime(2026, 12, 14, tzinfo=timezone.utc)


def job(random_failures, recent, without_stopped_tests, last):
    return {"job_group": "linux | test", "random_failures": random_failures, "recent_random_failures": recent,
            "recent_without_stopped_tests": without_stopped_tests, "last_random_failure": last}


class StoppedTests(unittest.TestCase):
    def test_a_job_that_failed_mostly_because_of_stopped_tests(self):
        self.assertEqual(
            "`linux \\| test` failed at random 390 times, 35 of them in the last four weeks of the data, the last time on "
            "December 4. But in 25 of these 35, the logs name only tests that have "
            "[stopped failing](../rerun-study-protocol.md#recommendations), so I give no recommendation for it.",
            pages.stopped(job(390, 35, 10, datetime(2026, 12, 4, tzinfo=timezone.utc)), START, END))

    def test_a_job_that_fails_less_often_than_before(self):
        # One of its nine failures came from a stopped test, but all nine would be too few as well.
        text = pages.stopped(job(134, 9, 8, datetime(2026, 12, 13, tzinfo=timezone.utc)), START, END)
        self.assertIn("but only 9 times in the last four weeks of the data, less than half as often as usual", text)
        self.assertNotIn("the logs name", text)

    def test_a_job_that_does_not_fail_any_more(self):
        text = pages.stopped(job(379, 0, 0, datetime(2026, 11, 3, tzinfo=timezone.utc)), START, END)
        self.assertIn("but not once in the last four weeks of the data, the last time on November 3. It may be fixed", text)

    def test_stopped_tests_share_one_table(self):
        test = {"test": "TestOne", "failed_runs": 18, "pull_requests": 17, "last_failure": datetime(2026, 11, 25, tzinfo=timezone.utc)}
        text = pages.stopped_tests([test, {**test, "test": "TestTwo"}])
        self.assertEqual(2, len(text))
        self.assertIn("| `TestOne` | 18 | 17 | November 25 |\n| `TestTwo` |", text[1])
        self.assertEqual([], pages.stopped_tests([]))

    def test_fixed_tests_link_the_fix(self):
        test = {"test": "TestOne", "fixed_at": datetime(2026, 12, 20, 15, 58, tzinfo=timezone.utc), "link": "https://example.com/1",
                "last_failure": datetime(2026, 12, 19, tzinfo=timezone.utc)}
        text = pages.fixed_tests("Trino", [test])
        self.assertIn("but Trino has fixed them since", text[0])
        self.assertIn("| `TestOne` | [December 20](https://example.com/1) | December 19 |", text[1])
        self.assertEqual([], pages.fixed_tests("Trino", []))


class Certainty(unittest.TestCase):
    def test_the_interval_comes_from_the_model(self):
        # 31 of 50 second reruns of Trino.
        interval = {"successes": 31, "runs": 50, "low": 0.4815, "high": 0.7414}
        self.assertEqual("31 of 50 (62.0%, 48.1–74.1%)", pages.with_interval(31, 50, interval))
        self.assertEqual("9 of 24", pages.with_interval(9, 24, None))
        with self.assertRaisesRegex(ValueError, "the page shows 32 of 50"):
            pages.with_interval(32, 50, interval)

    def test_the_advice_on_second_reruns_says_if_the_difference_can_be_chance(self):
        advice = [{"recommendation": "Check the failure before a second rerun"}]
        chance, real = ({"holds": holds, "adjusted_p_value": p} for holds, p in ((False, 0.0764749), (True, 0.0008)))
        self.assertIn("can also be chance", pages.not_confirmed(advice, chance)[0])
        self.assertIn("(p = 0.076)", pages.not_confirmed(advice, chance)[0])
        for recommendations, comparison in ((advice, real), ([], chance), (advice, None)):
            self.assertEqual([], pages.not_confirmed(recommendations, comparison))


if __name__ == "__main__":
    unittest.main()
