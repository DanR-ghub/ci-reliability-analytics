import gzip
import json
import sys
import unittest
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ingest_github import ingest, parse_utc
from replay_rerun_cohort import CapturedActions, coverage, stored_job_exclusions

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
        self.assertIn(124221178219, {job["id"] for job in api.jobs("", 41101853386, 2)})

        run = api.runs[41101853386]
        history = next(item for item in snapshot["histories"] if item["run"]["id"] == run["id"])
        api = CapturedActions({**snapshot, "histories": [history]})
        created = parse_utc(run["created_at"])
        end = created + timedelta(seconds=1)
        with TemporaryDirectory() as directory:
            database = Path(directory) / "ingest.duckdb"
            args = (database, api, snapshot["repository"], snapshot["workflow_id"])
            ingest(*args, "incremental", created - timedelta(days=1), created)
            with duckdb.connect(str(database)) as db:
                # Simulate an existing store created before exclusion tracking.
                db.execute("drop table ingestion.job_exclusions")
            self.assertEqual(ingest(*args, "incremental", until=end)[0], 1)
            self.assertEqual(ingest(*args, "backfill", created, end)[0], 0)
            self.assertEqual(stored_job_exclusions(database), api.excluded_job_details)
            with duckdb.connect(str(database), read_only=True) as db:
                self.assertEqual(db.execute("select count(*) from raw.jobs").fetchone()[0], api.loaded_jobs)
                self.assertEqual(db.execute("select count(*) from raw.attempts").fetchone()[0], run["run_attempt"])
                self.assertEqual(db.execute("select pending_mode from ingestion.progress").fetchone()[0], None)

        history["attempts"][1]["jobs"] = None
        with self.assertRaisesRegex(ValueError, "No captured job listing"):
            CapturedActions({**snapshot, "histories": [history]})
