import json
import sys
import unittest
from contextlib import redirect_stdout
from http.client import IncompleteRead
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "rerun_study"))

from capture_data import (PatientActions, draw_sample, earlier_window, finished_weeks, first_start, last_end, list_runs,
                          read_attempts, rerun_attempts_after_failure, resume)
import capture_recovery_times
import capture_unstarted_runs
from check_data import review
from export_report_data import export
from github_actions_api import GitHubActions
from ingest_github import parse_utc
from raw_files import write_batch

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

    def test_collects_each_week_once_it_ended_seven_days_ago(self):
        end = parse_utc("2026-11-23T00:00:00Z")
        self.assertEqual(finished_weeks(end, parse_utc("2026-12-06T23:59:59Z")), [])
        weeks = finished_weeks(end, parse_utc("2026-12-14T08:00:00Z"))
        self.assertEqual(weeks, [
            {"start": "2026-11-23T00:00:00Z", "end": "2026-11-30T00:00:00Z",
             "attempt_start_cutoff": "2026-12-07T00:00:00Z"},
            {"start": "2026-11-30T00:00:00Z", "end": "2026-12-07T00:00:00Z",
             "attempt_start_cutoff": "2026-12-14T00:00:00Z"},
        ])

    def test_continues_where_the_newest_folder_of_the_project_ends(self):
        def window(start, end):
            return {"schema_version": 1, "repository": "Example/Project", "workflow_id": 1,
                    "window": {"start": start, "end": end, "attempt_start_cutoff": end},
                    "enumerations": {"after": {"runs": []}}, "histories": []}

        with TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaisesRegex(ValueError, "No folder of example/project"):
                last_end("example/project", root)
            write_batch(window("2026-09-28T00:00:00Z", "2026-11-23T00:00:00Z"), root)
            write_batch(window("2026-11-23T00:00:00Z", "2026-11-30T00:00:00Z"), root)
            self.assertEqual(last_end("example/project", root), parse_utc("2026-11-30T00:00:00Z"))
            self.assertEqual(first_start("example/project", root), parse_utc("2026-09-28T00:00:00Z"))

    def test_collects_one_earlier_window_up_to_the_oldest_folder(self):
        start = parse_utc("2026-09-28T00:00:00Z")
        self.assertEqual(earlier_window(start, parse_utc("2026-06-01T00:00:00Z")), [
            {"start": "2026-06-01T00:00:00Z", "end": "2026-09-28T00:00:00Z",
             "attempt_start_cutoff": "2026-10-05T00:00:00Z"},
        ])
        self.assertEqual(earlier_window(parse_utc("2026-02-09T00:00:00Z"), parse_utc("2026-06-01T00:00:00Z")), [])

    def test_a_sample_keeps_the_same_share_of_runs_every_time(self):
        runs = range(1, 101)
        sample = draw_sample(runs, 0.3, "pytorch-2026-06-01")
        self.assertEqual(30, len(sample))
        self.assertEqual(sample, draw_sample(reversed(runs), 0.3, "pytorch-2026-06-01"))
        self.assertEqual(list(runs), draw_sample(runs, None, "next.js-2026-06-01"))

    def test_an_empty_week_stops_the_collection_without_saving_anything(self):
        class NoRuns:
            def runs(self, *arguments, **options):
                return []

        window = {"start": "2026-11-23T00:00:00Z", "end": "2026-11-30T00:00:00Z"}
        with TemporaryDirectory() as folder:
            path = Path(folder) / "runs.json"
            with self.assertRaisesRegex(RuntimeError, "GitHub listed no runs .* Nothing was saved"):
                list_runs(NoRuns(), "source", 1, window, path)
            self.assertFalse(path.exists())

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
        failed = {"run_id": 1, "run_attempt": 1, "conclusion": "failure", "run_started_at": "2026-11-02T10:00:00Z"}
        rerun = {**failed, "run_attempt": 2, "by_bot": True}
        batch = {
            "cohorts": [{"window_start": "2026-11-02T00:00:00Z", "window_end": "2026-11-04T00:00:00Z",
                         "attempt_start_cutoff": "2026-11-11T00:00:00Z"}],
            "runs": [{"created_at": "2026-11-02T10:00:00Z"}],
            "attempts": [rerun, failed],
        }
        self.assertEqual(review(batch), {"runs": 1, "failed": 1, "rerun": 1, "by_bot": 1, "notes": [
            "small sample", "mostly bots", "1 weekdays without runs"]})

    def test_waits_for_the_rate_limit_and_server_errors(self):
        waits = []
        answers = [RuntimeError("failed (HTTP 403; server wait is 900 seconds)"),
                   RuntimeError("failed (HTTP 502)"), ({}, "")]
        with patch.object(GitHubActions, "read", side_effect=answers):
            self.assertEqual(PatientActions(sleep=waits.append).get("https://api.github.com/repos/o/r"), ({}, ""))
        self.assertEqual(waits, [905, 30])

    def test_reads_a_log_without_sending_the_token_to_the_storage(self):
        class Response(BytesIO):
            def __init__(self, body=b"", **headers):
                super().__init__(body)
                self.headers = headers

        answers = [Response(Location="https://storage.example/log"), Response(b"the log")]
        requests = []

        class Opener:
            def open(self, request, timeout):
                requests.append(request)
                return answers.pop(0)

        actions = GitHubActions("secret", file_opener=Opener())
        self.assertEqual(actions.log("https://api.github.com/repos/o/r/actions", 7), b"the log")
        self.assertEqual([request.full_url for request in requests],
                         ["https://api.github.com/repos/o/r/actions/jobs/7/logs", "https://storage.example/log"])
        self.assertEqual([request.has_header("Authorization") for request in requests], [True, False])

        answers[:] = [Response(Location="http://storage.example/log")]
        with self.assertRaisesRegex(ValueError, "Expected a redirect to the log"):
            actions.log("https://api.github.com/repos/o/r/actions", 7)

    def test_tries_again_when_the_connection_drops(self):
        class Response(BytesIO):
            headers = {}

        answers = [IncompleteRead(b"{", 10), ConnectionResetError(), Response(b"{}")]

        class Opener:
            def open(self, request, timeout):
                answer = answers.pop(0)
                if isinstance(answer, Exception):
                    raise answer
                return answer

        waits = []
        actions = GitHubActions(opener=Opener(), sleep=waits.append)
        self.assertEqual(actions.get("https://api.github.com/repos/o/r/actions/runs"), ({}, ""))
        self.assertEqual(waits, [1, 2])

    def ask_for_unstarted_runs(self, *answers):
        """The result of a request and the waits before it, with these answers from GitHub."""
        answers = [answer if isinstance(answer, Exception) else BytesIO(json.dumps(answer).encode())
                   for answer in answers]
        waits = []
        with (patch.object(capture_unstarted_runs, "urlopen", side_effect=answers),
              patch.object(capture_unstarted_runs.time, "sleep", waits.append),
              patch.dict("os.environ", GITHUB_TOKEN="test")):
            try:
                return capture_unstarted_runs.request("https://api.github.com/graphql", {}), waits
            except RuntimeError as error:
                return str(error), waits

    def test_a_deleted_run_does_not_stop_the_search_for_unstarted_runs(self):
        answer = {"data": {"nodes": [{"databaseId": 1}, None]}, "errors": [{"type": "NOT_FOUND", "message": "No node"}]}
        self.assertEqual(self.ask_for_unstarted_runs(answer), (answer, []))
        limited = {"data": None, "errors": [{"type": "FORBIDDEN", "message": "Not allowed"}]}
        self.assertEqual(self.ask_for_unstarted_runs(limited), ("GitHub could not answer: Not allowed", []))

    def capture(self, script, runs, **github):
        """The rows that a script writes for these runs, with a stand-in for the database and for GitHub."""
        written = []
        runs = [{"repository": "o/r", "window": "week", **run} for run in runs]
        with (TemporaryDirectory() as folder, patch.object(script, "ROOT", Path(folder)),
              patch.object(script, "folders_without", return_value={"week": Path(folder)}),
              patch.object(script, "window_rows", return_value=runs), patch.object(script.duckdb, "connect"),
              patch.object(script, "write_helper", lambda folders, table, rows: written.extend(rows)),
              patch.multiple(script, **github), patch.object(sys, "argv", ["capture"]), redirect_stdout(StringIO())):
            (Path(folder) / "data/local").mkdir(parents=True)
            script.main()
        return written

    def test_a_deleted_run_stays_a_failed_run(self):
        def request(url, body=None):
            nodes = [{"databaseId": 7, "checkSuite": {"checkRuns": {"totalCount": 0}}}, None,
                     {"databaseId": 9, "checkSuite": {"checkRuns": {"totalCount": 3}}}]
            return {"data": {"nodes": nodes}} if body else {"id": 1}

        rows = self.capture(capture_unstarted_runs, [{"run_id": 7}, {"run_id": 8}, {"run_id": 9}], request=request)
        self.assertEqual([row["run_id"] for row in rows], [7])

    def test_the_collection_stops_if_most_runs_of_a_project_are_missing(self):
        class Gone:
            def attempt(self, source, run_id, number):
                raise RuntimeError("GitHub API request failed (HTTP 404)")

        def request(url, body=None):
            return {"data": {"nodes": [None, None, None]}} if body else {"id": 1}

        runs = [{"run_id": run_id, "green_attempt": 2} for run_id in (7, 8, 9)]
        with self.assertRaisesRegex(RuntimeError, "o/r: GitHub has only 0 of 3 failed runs"):
            self.capture(capture_unstarted_runs, runs, request=request)
        with self.assertRaisesRegex(RuntimeError, "only 0 of 3 runs that turned green"):
            self.capture(capture_recovery_times, runs, PatientActions=lambda token: Gone())

    def test_a_deleted_run_gets_no_recovery_time(self):
        class Actions:
            def attempt(self, source, run_id, number):
                if run_id == 8:
                    raise RuntimeError("GitHub API request failed (HTTP 404)")
                return {"updated_at": f"2026-11-01T1{number}:00:00Z"}

        runs = [{"run_id": run_id, "green_attempt": 2} for run_id in (7, 8)]
        rows = self.capture(capture_recovery_times, runs, PatientActions=lambda token: Actions())
        self.assertEqual([(row["run_id"], row["failed_at"], row["green_at"]) for row in rows],
                         [(7, "2026-11-01T11:00:00Z", "2026-11-01T12:00:00Z")])

    def test_the_report_needs_the_recovery_times_of_every_folder_but_not_of_every_run(self):
        with TemporaryDirectory() as folder, duckdb.connect() as db:
            db.execute("""
                create schema rerun_input; create schema report;
                create table rerun_input.raw_files as select unnest([
                    'raw/a/week/runs.jsonl.gz', 'raw/a/week/recovery_times.jsonl.gz', 'raw/b/week/runs.jsonl.gz'
                ]) as path;
                create table report.report_failed_runs as
                    select 7 as run_id, true as recovered, null::int as seconds_to_green;
            """)
            with self.assertRaisesRegex(ValueError, "No times to green in raw/b/week$"):
                export(db, Path(folder))
            db.execute("insert into rerun_input.raw_files values ('raw/b/week/recovery_times.jsonl.gz')")
            self.assertEqual({"report_failed_runs": 1}, export(db, Path(folder)))

    def test_only_temporary_errors_are_tried_again(self):
        def http(code):
            return HTTPError("https://api.github.com/graphql", code, "error", {}, None)

        result, waits = self.ask_for_unstarted_runs(http(401))
        self.assertIn("401", result)
        self.assertEqual(waits, [])
        self.assertEqual(self.ask_for_unstarted_runs(http(502), http(403), TimeoutError(), {}), ({}, [5, 10, 20]))


if __name__ == "__main__":
    unittest.main()
