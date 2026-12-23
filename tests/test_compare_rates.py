"""The adjustment for many comparisons, on small examples with known answers."""

import csv
import sys
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "rerun_study"))

from adjust_comparisons import FAMILIES, adjust  # noqa: E402
from compare_rates import compare, compare_months, effective_weeks, holm, p_value, times_fewer_runs  # noqa: E402


class CompareRatesTests(unittest.TestCase):
    def test_students_t_has_the_values_of_the_tables(self):
        for t, freedom in ((12.706, 1), (2.571, 5), (2.228, 10), (1.980, 120)):
            with self.subTest(freedom):
                self.assertAlmostEqual(0.05, float(p_value(t, freedom)), places=4)

    def test_each_family_is_adjusted_on_its_own(self):
        # The values that a reader proposed in issue #102. Pooled, the first one would be 0.048.
        rows = [{"family": family, "p_value": p} for family, p in (("a", 0.012), ("b", 0.019), ("a", 0.041), ("b", 0.80))]
        self.assertEqual([0.024, 0.038, 0.041, 0.80], [round(r["adjusted_p_value"], 3) for r in adjust(rows)])
        self.assertEqual(0.048, round(holm([0.012, 0.041, 0.019, 0.80])[0], 3))

    def test_the_stored_comparisons_are_the_published_ones(self):
        with (ROOT / "dbt/seeds/rate_comparisons.csv").open(encoding="utf-8", newline="") as file:
            stored = list(csv.DictReader(file))
        self.assertEqual(FAMILIES, Counter(row["family"] for row in stored))
        again = adjust([{"family": row["family"], "p_value": float(row["p_value"])} for row in stored])
        for row, expected in zip(stored, again, strict=True):
            with self.subTest(row["family"], first=row["first"], second=row["second"]):
                self.assertAlmostEqual(expected["adjusted_p_value"], float(row["adjusted_p_value"]), places=4)
                self.assertEqual(str(expected["holds"]), row["holds"])

    def test_one_large_week_does_not_count_as_several(self):
        self.assertEqual(4, effective_weeks([10, 10, 10, 10]))
        self.assertLess(effective_weeks([970, 10, 10, 10]), 1.1)

    def test_weeks_that_differ_make_a_difference_less_certain(self):
        runs = np.full(8, 50)
        first, last = np.array([1, 1, 1, 1, 0, 0, 0, 0]) * runs, np.array([0, 0, 0, 0, 1, 1, 1, 1]) * runs
        steady = compare(last * 0.6, last, first * 0.4, first)
        uneven = compare(last * np.tile([0.3, 0.9], 4), last, first * np.tile([0.1, 0.7], 4), first)
        self.assertAlmostEqual(0.2, float(steady[0]))
        self.assertAlmostEqual(0.2, float(uneven[0]))
        # With the same share in every week, the error is the one of independent runs.
        self.assertAlmostEqual(np.sqrt(2 * 0.24 / 200), float(steady[1]))
        self.assertGreater(uneven[2], 10 * steady[2])

    def test_months_use_the_spread_of_all_the_weeks(self):
        runs, month = np.full(8, 50), np.repeat([0, 1], 4)
        steady, = compare_months(np.repeat([20, 30], 4), runs, month, [(0, 1)])
        uneven, = compare_months(np.array([5, 35, 5, 35, 15, 45, 15, 45]), runs, month, [(0, 1)])
        self.assertAlmostEqual(float(steady[0]), float(uneven[0]))
        self.assertLess(steady[2], 0.05)
        self.assertGreater(uneven[2], 0.05)

    def test_an_interval_never_gets_narrower(self):
        self.assertEqual(1, times_fewer_runs(np.array([20, 20, 20]), np.array([50, 50, 50])))
        self.assertGreater(times_fewer_runs(np.array([5, 45, 5, 45]), np.full(4, 50)), 10)


if __name__ == "__main__":
    unittest.main()
