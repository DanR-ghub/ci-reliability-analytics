import hashlib
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from run_rerun_kpis import build_kpis


class ThreeWorkflowCohortTests(unittest.TestCase):
    def test_published_snapshots_reproduce_each_workflow(self):
        directory = ROOT / "data/cohorts"
        manifest = directory / "phase-2-2026-09-28--2026-11-23-validation.json"
        workflows = json.loads(manifest.read_text(encoding="utf-8"))["workflows"]
        keys = {(w["repository"].lower(), w["workflow"]["id"]) for w in workflows}
        self.assertEqual(len(workflows), 3)
        self.assertEqual(keys, {("microsoft/typescript", 73), ("google/guava", 6794244), ("docker/compose", 12764968)})

        snapshots = []
        for workflow in workflows:
            snapshot = directory / workflow["snapshot"]
            self.assertEqual(hashlib.sha256(snapshot.read_bytes()).hexdigest(), workflow["sha256"])
            snapshots.append(snapshot)

        with TemporaryDirectory() as folder:
            output = Path(folder) / "phase2.duckdb"
            build_kpis(snapshots, output)
            with duckdb.connect(str(output), read_only=True) as db:
                tables = (
                    ("rerun_workflow_kpis", "kpis"),
                    ("rerun_workflow_job_time", "job_time"),
                )
                for table, field in tables:
                    cursor = db.execute(f"select * from analytics.{table}")
                    columns = [column[0] for column in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                    results = {(row["repository"], row["workflow_id"]): row for row in rows}
                    self.assertEqual(len(rows), len(workflows))
                    self.assertEqual(results.keys(), keys)
                    for workflow in workflows:
                        key = (workflow["repository"].lower(), workflow["workflow"]["id"])
                        with self.subTest(table=table, repository=key[0]):
                            expected = workflow[field]
                            self.assertEqual({name: results[key][name] for name in expected}, expected)
