import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import duckdb

from raw_files import folders_without, read_batch, read_lines, window_of, window_rows, write_batch, write_helper
from run_rerun_kpis import collect_inputs
from write_manifest import digest


def snapshot(**changes):
    run = {"id": 7, "workflow_id": 1, "event": "pull_request", "status": "completed", "conclusion": "failure",
           "created_at": "2026-11-02T10:00:00Z", "run_started_at": "2026-11-02T10:00:00Z", "run_attempt": 2,
           "by_bot": False}
    attempts = [{"attempt": {"id": 7, "run_attempt": 1, "status": "completed", "conclusion": "failure",
                             "run_started_at": "2026-11-02T10:00:00Z", "by_bot": False}, "jobs": None},
                {"attempt": {"id": 7, "run_attempt": 2, "status": "completed", "conclusion": "success",
                             "run_started_at": "2026-11-02T11:00:00Z", "by_bot": True},
                 "jobs": [{"id": 9, "run_id": 7, "name": "test", "labels": ["ubuntu-latest"], "status": "completed",
                           "conclusion": "success", "started_at": "2026-11-02T11:00:05Z",
                           "completed_at": "2026-11-02T11:03:00Z"}]}]
    value = {"schema_version": 1, "repository": "Example/Project", "workflow_id": 1,
             "window": {"start": "2026-11-02T00:00:00Z", "end": "2026-11-09T00:00:00Z",
                        "attempt_start_cutoff": "2026-11-16T00:00:00Z"},
             "enumerations": {"after": {"started_at": "2026-11-17T08:00:00Z", "finished_at": "2026-11-17T08:05:00Z",
                                        "runs": [run]}},
             "histories": [{"run": {"id": 7, "workflow_id": 1}, "attempts": attempts}]}
    return value | changes


class RawFileTests(unittest.TestCase):
    def test_a_snapshot_becomes_one_folder_of_identical_files_every_time(self):
        with TemporaryDirectory() as first, TemporaryDirectory() as second:
            folders = [write_batch(snapshot(), Path(root)) for root in (first, second)]
            self.assertEqual(folders[0].relative_to(first).as_posix(), "example-project/2026-11-02--2026-11-09")
            names = sorted(path.name for path in folders[0].iterdir())
            self.assertEqual(names, ["attempts.jsonl.gz", "cohorts.jsonl.gz", "jobs.jsonl.gz", "runs.jsonl.gz"])
            self.assertEqual([digest(folders[0] / name) for name in names], [digest(folders[1] / name) for name in names])
            batch = read_batch(folders[0])
            self.assertEqual([row["has_job_listing"] for row in batch["attempts"]], [False, True])
            self.assertEqual(batch["jobs"][0]["run_attempt"], 2)
            self.assertEqual(batch["cohorts"][0]["collection_finished_at"], "2026-11-17T08:05:00Z")

    def test_a_record_of_another_workflow_is_refused(self):
        value = snapshot()
        value["enumerations"]["after"]["runs"][0]["workflow_id"] = 2
        with TemporaryDirectory() as root, self.assertRaisesRegex(ValueError, "different workflow"):
            write_batch(value, Path(root))

    def test_helper_files_go_to_the_folders_that_lack_them(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            first = write_batch(snapshot(), root)
            later = {"start": "2026-11-09T00:00:00Z", "end": "2026-11-16T00:00:00Z",
                     "attempt_start_cutoff": "2026-11-23T00:00:00Z"}
            second = write_batch(snapshot(window=later), root)
            windows = {window_of(folder): folder for folder in (first, second)}
            self.assertEqual(folders_without("unstarted_runs", root), windows)

            db = duckdb.connect()
            db.execute("set timezone = 'UTC'")
            db.execute("create schema staging")
            db.execute("create table staging.stg_rerun__cohorts as select * from (values "
                       "('example/project', '2026-11-02T00:00:00Z'::timestamptz), "
                       "('example/project', '2026-11-09T00:00:00Z'::timestamptz)) as t(repository, window_start)")
            query = """select * from (values ('example/project', '2026-11-02T00:00:00Z'::timestamptz, 7),
                       ('example/project', '2026-11-09T00:00:00Z'::timestamptz, 8)) as t(repository, window_start, run_id)"""
            only_second = {key: folder for key, folder in windows.items() if folder == second}
            rows = window_rows(db, query, only_second)
            self.assertEqual([row["run_id"] for row in rows], [8])

            write_helper(only_second, "unstarted_runs", rows)
            self.assertEqual(read_lines(second / "unstarted_runs.jsonl.gz"),
                             [{"repository": "example/project", "run_id": 8}])
            self.assertEqual(list(folders_without("unstarted_runs", root).values()), [first])

            write_helper({key: first for key, folder in windows.items() if folder == first}, "unstarted_runs", [])
            self.assertEqual(read_lines(first / "unstarted_runs.jsonl.gz"), [])
            self.assertEqual(folders_without("unstarted_runs", root), {})

    def test_a_folder_missing_from_the_database_gets_no_helper_file(self):
        with TemporaryDirectory() as directory:
            folder = write_batch(snapshot(), Path(directory))
            db = duckdb.connect()
            db.execute("create schema staging")
            db.execute("create table staging.stg_rerun__cohorts (repository varchar, window_start timestamptz)")
            with self.assertRaisesRegex(ValueError, "The database has no data from"):
                window_rows(db, "select 1", {window_of(folder): folder})

    def test_a_folder_without_helper_files_loads_only_while_they_are_collected(self):
        with TemporaryDirectory() as directory:
            folder = write_batch(snapshot(), Path(directory))
            db = duckdb.connect()
            db.execute("create schema rerun_input")
            db.execute("create table rerun_input.raw_files (path varchar, source varchar, collected_at timestamptz, "
                       "sha256 varchar)")
            with self.assertRaisesRegex(ValueError, "has no unstarted_runs, recovery_times, failed_jobs, failure_causes"):
                collect_inputs(db, [folder], Path(directory), {})
            files = collect_inputs(db, [folder], Path(directory), {}, allow_incomplete=True)
            self.assertEqual(files["runs"], [folder / "runs.jsonl.gz"])
            self.assertEqual(files["failed_jobs"], [])


if __name__ == "__main__":
    unittest.main()
