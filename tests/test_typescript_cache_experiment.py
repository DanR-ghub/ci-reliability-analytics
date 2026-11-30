import copy
from pathlib import Path
import runpy
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from typescript_cache_plan import PAIRS, REVISIONS

analysis = runpy.run_path(str(SCRIPTS / "analyze-typescript-cache.py"))
analyze = analysis["analyze"]
PHASES = analysis["PHASES"]


def sample(treatment_time=750):
    baseline = {
        "build_cache": "empty",
        "elapsed_ms": 1000,
        "built_with_race": True,
        "exit_codes": dict.fromkeys(PHASES, 0),
        "phases_ms": dict.fromkeys(PHASES, 100),
        "compiler_version": "fixture version",
        "checks": {"single_threaded": "", "default": ""},
    }
    treatment = copy.deepcopy(baseline)
    treatment.update(build_cache="restored", elapsed_ms=treatment_time)
    treatment["phases_ms"]["restore"] = 10
    common = {
        "status": "valid",
        "attempt": 1,
        "archive_sha256": "0" * 64,
        "dependency_hashes": {"package-lock.json": "0" * 64},
        "arms": {"A": baseline, "B": treatment},
    }
    return [copy.deepcopy({**spec, **common}) for spec in PAIRS.values()]


class TypeScriptCacheAnalysisTests(unittest.TestCase):
    def test_commit_means_are_the_units_for_the_interval(self):
        records = sample()
        times = dict(zip(REVISIONS, (950, 900, 850, 800, 750), strict=True))
        for record in records:
            record["arms"]["B"]["elapsed_ms"] = times[record["revision"]]
        decision = analyze(records)
        self.assertEqual(decision["valid_pairs"], 20)
        self.assertEqual(list(decision["commit_means_pct"].values()), [5, 10, 15, 20, 25])
        self.assertEqual(decision["estimate_pct"], 15)
        lower, upper = decision["interval_95_pct"]
        self.assertAlmostEqual(lower, 5.183784192)
        self.assertAlmostEqual(upper, 24.816215808)
        self.assertEqual(decision["decision"], "inconclusive")

    def test_threshold_requires_a_strict_interval_bound(self):
        self.assertEqual(analyze(sample(750))["decision"], "meets_practical_threshold")
        self.assertEqual(analyze(sample(950))["decision"], "below_practical_threshold")
        self.assertEqual(analyze(sample(900))["decision"], "inconclusive")

    def test_missing_pair_or_changed_checks_block_a_decision(self):
        records = sample()
        self.assertEqual(analyze(records[:-1])["valid_pairs"], 19)
        records[0]["arms"]["B"]["checks"]["default"] = "different diagnostic"
        result = analyze(records)
        self.assertEqual(result["valid_pairs"], 19)
        self.assertEqual(result["decision"], "inconclusive")

    def test_only_setup_failures_can_be_retried_once(self):
        records = sample()
        original = records.pop(0)
        records.extend([
            {**original, "status": "setup_failed"},
            {**original, "attempt": 3},
        ])
        self.assertEqual(analyze(records)["valid_pairs"], 20)
        records[-2]["status"] = "validation_failed"
        self.assertEqual(analyze(records)["valid_pairs"], 19)


if __name__ == "__main__":
    unittest.main()
