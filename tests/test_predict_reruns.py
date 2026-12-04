import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rerun_study"))

from predict_reruns import split


class PredictRerunsTests(unittest.TestCase):
    def test_training_uses_only_outcomes_known_before_the_test_period(self):
        start = datetime(2026, 11, 1)
        runs = [{"created_at": start + timedelta(days=day), "ended_at": start + timedelta(days=day, hours=1)}
                for day in range(10)]
        runs[2]["ended_at"] = start + timedelta(days=8)
        runs[3]["ended_at"] = None

        train, test = split(runs[::-1])

        self.assertEqual(runs[:2] + runs[4:7], train)
        self.assertEqual(runs[7:], test)


if __name__ == "__main__":
    unittest.main()
