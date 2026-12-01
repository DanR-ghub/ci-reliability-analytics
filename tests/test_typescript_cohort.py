import gzip
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from replay_rerun_cohort import CapturedActions, coverage, parse_utc

COHORT = ROOT / "data/cohorts/typescript-ci-2026-10-26--2026-11-23"


class TypeScriptCohortTests(unittest.TestCase):
    def test_inconsistent_job_is_preserved_in_capture_and_excluded_from_replay(self):
        with gzip.open(COHORT.with_suffix(".json.gz"), "rt", encoding="utf-8") as file:
            snapshot = json.load(file)
        expected = json.loads(COHORT.with_name(COHORT.name + "-validation.json").read_text(encoding="utf-8"))
        start, end = [parse_utc(snapshot["window"][field]) for field in ("start", "end")]
        api = CapturedActions(snapshot)
        self.assertEqual(coverage(snapshot, api, start, end), expected["coverage"])
        self.assertEqual(api.loaded_jobs, expected["raw_tables"]["jobs"]["rows"])
        self.assertEqual(api.excluded_jobs, expected["jobs_excluded_by_raw_schema"])
        self.assertIn({
            "run_id": 41101853386, "run_attempt": 2, "job_id": 124221178219,
            "status": "in_progress", "conclusion": "success",
        }, api.excluded_jobs)
        self.assertTrue(all(job["id"] != 124221178219 for job in api.jobs("", 41101853386, 2)))
