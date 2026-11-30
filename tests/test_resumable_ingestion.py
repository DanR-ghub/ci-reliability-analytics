import io
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from email.message import Message
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit

import duckdb


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from github_actions_api import GitHubActions
from ingest_github import ingest
from run_pilot import run_pipeline


SOURCE = "training/example"
WORKFLOW = 73
RUNS = f"https://api.github.com/repos/{SOURCE}/actions"
START = datetime(2026, 1, 1, tzinfo=timezone.utc)
TOMORROW = START + timedelta(days=1)
EXTENDED = START + timedelta(days=9)
SECOND = timedelta(seconds=1)


def payload(data, **headers):
    response = io.BytesIO(json.dumps(data).encode())
    response.headers = headers
    return response


def failure(code, body="error", **headers):
    message = Message()
    for name, value in headers.items():
        message[name] = value
    return HTTPError(RUNS, code, "simulated", message, io.BytesIO(body.encode()))


class GitHubApiTests(unittest.TestCase):
    def test_retry_after_and_primary_reset(self):
        opener = MagicMock()
        opener.open.side_effect = [
            failure(429, **{"Retry-After": "3"}),
            failure(403, **{"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "109"}),
            payload({"ok": True}),
        ]
        wait = MagicMock()
        api = GitHubActions(opener=opener, sleep=wait, clock=lambda: 100)
        self.assertEqual(api.get(RUNS)[0], {"ok": True})
        self.assertEqual([call.args[0] for call in wait.call_args_list], [3, 9])

    def test_transient_retries_are_bounded(self):
        opener = MagicMock()
        opener.open.side_effect = [failure(503) for _ in range(4)]
        wait = MagicMock()
        api = GitHubActions(opener=opener, sleep=wait)
        with self.assertRaisesRegex(RuntimeError, "HTTP 503"):
            api.get(RUNS)
        self.assertEqual(opener.open.call_count, 4)
        self.assertEqual([call.args[0] for call in wait.call_args_list], [1, 2, 4])

    def test_long_server_wait_and_ordinary_forbidden_fail_without_retry(self):
        for error in (failure(429, **{"Retry-After": "600"}), failure(403, "Resource not accessible")):
            opener = MagicMock()
            opener.open.side_effect = error
            wait = MagicMock()
            with self.assertRaises(RuntimeError):
                GitHubActions(opener=opener, sleep=wait).get(RUNS)
            self.assertEqual(opener.open.call_count, 1)
            wait.assert_not_called()

    def test_capped_run_window_is_split_even_at_exactly_one_thousand(self):
        opener = MagicMock()
        opener.open.side_effect = [
            payload({"total_count": 1000, "workflow_runs": []}),
            payload({"total_count": 1, "workflow_runs": [{"id": 7}]}),
            payload({"total_count": 1, "workflow_runs": [{"id": 8}]}),
        ]
        api = GitHubActions(opener=opener, sleep=MagicMock())
        self.assertEqual(list(api.completed_runs(RUNS, WORKFLOW, START, START + 2 * SECOND)),
                         [{"id": 7}, {"id": 8}])
        queries = [parse_qs(urlsplit(c.args[0].full_url).query)["created"][0] for c in opener.open.call_args_list]
        self.assertEqual(queries[1:], [
            "2026-01-01T00:00:00Z..2026-01-01T00:00:00Z",
            "2026-01-01T00:00:01Z..2026-01-01T00:00:01Z",
        ])

    def test_unsplittable_window_fails(self):
        opener = MagicMock()
        opener.open.return_value = payload({"total_count": 1000, "workflow_runs": []})
        with self.assertRaisesRegex(RuntimeError, "one-second"):
            list(GitHubActions(opener=opener).completed_runs(RUNS, WORKFLOW, START, START + SECOND))
        opener.open.assert_called_once()

    def test_repeated_keys_during_pagination_fail_instead_of_skipping_rows(self):
        opener = MagicMock()
        opener.open.side_effect = [
            payload({"total_count": 2, "jobs": [{"id": 7}]}, Link=f'<{RUNS}?page=2>; rel="next"'),
            payload({"total_count": 2, "jobs": [{"id": 7}]}),
        ]
        with self.assertRaisesRegex(RuntimeError, "repeated jobs ID"):
            GitHubActions(opener=opener).collect(RUNS, "jobs")

    def test_pagination_cannot_forward_authorization_to_another_host(self):
        opener = MagicMock()
        opener.open.return_value = payload(
            {"total_count": 2, "jobs": [{"id": 7}]}, Link='<https://example.com>; rel="next"'
        )
        with self.assertRaisesRegex(ValueError, "GitHub REST API URL"):
            GitHubActions("test-token", opener=opener).collect(RUNS, "jobs")
        opener.open.assert_called_once()


class SimulatedActions:
    def __init__(self):
        self.created = {
            101: START + timedelta(hours=1),
            102: START + timedelta(hours=2),
            103: START + timedelta(days=7),
            104: START + timedelta(days=8),
        }
        self.outcomes = {101: ["failure"], 102: ["success"], 103: ["failure"], 104: ["cancelled"]}
        self.interrupt = False
        self.attempt_calls = []
        self.interrupted_job_pages = 0

    @staticmethod
    def page(url, query, key, items):
        index = int(query.get("page", ["1"])[0])
        headers = {}
        if index < len(items):
            parsed = urlsplit(url)
            next_query = urlencode(dict(query, page=[index + 1]), doseq=True)
            next_url = urlunsplit(parsed._replace(query=next_query))
            headers["Link"] = f'<{next_url}>; rel="next"'
        return payload({"total_count": len(items), key: items[index - 1:index]}, **headers)

    def open(self, request, timeout):
        url = request.full_url
        parsed = urlsplit(url)
        query = parse_qs(parsed.query)
        path = parsed.path.split("/")
        if path[-2:] == [str(WORKFLOW), "runs"]:
            lower, upper = (datetime.fromisoformat(value) for value in query["created"][0].split(".."))
            runs = [
                {"id": run_id, "run_attempt": len(self.outcomes[run_id]), "workflow_id": WORKFLOW,
                 "status": "completed", "head_sha": "a" * 40, "created_at": created.isoformat()}
                for run_id, created in self.created.items() if lower <= created <= upper
            ]
            return self.page(url, query, "workflow_runs", runs)

        is_jobs = path[-1] == "jobs"
        run_id = int(path[-4] if is_jobs else path[-3])
        number = int(path[-2] if is_jobs else path[-1])
        conclusion = self.outcomes[run_id][number - 1]
        started = self.created[run_id] + timedelta(hours=number - 1)
        if number == 2:
            started = EXTENDED + timedelta(hours=1)
        if not is_jobs:
            self.attempt_calls.append((run_id, number))
            return payload({"id": run_id, "run_attempt": number, "status": "completed",
                            "conclusion": conclusion, "run_started_at": started.isoformat()})
        if self.interrupt and run_id == 104 and query.get("page") == ["2"]:
            self.interrupted_job_pages += 1
            raise failure(503)
        jobs = [
            {"id": run_id * 100 + number * 10 + job, "run_id": run_id, "status": "completed",
             "conclusion": conclusion, "started_at": started.isoformat(),
             "completed_at": (started + timedelta(minutes=1)).isoformat()}
            for job in range(2)
        ]
        return self.page(url, query, "jobs", jobs)


class RecoveryTests(unittest.TestCase):
    def test_resumed_incremental_and_late_backfill_equal_full_rebuild(self):
        transport = SimulatedActions()
        api = GitHubActions(opener=transport, sleep=lambda _: None)
        scratch = ROOT / "data" / "local"
        scratch.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix="ingestion-test-", dir=scratch) as directory:
            root = Path(directory)
            resumed = root / "resumed.duckdb"
            rebuilt = root / "full.duckdb"
            partial_kpi = root / "partial.duckdb"

            def run(path, mode, since=None, until=None):
                return ingest(path, api, SOURCE, WORKFLOW, mode, since, until)[0]

            self.assertEqual(run(resumed, "incremental", START, TOMORROW), 2)
            self.assertEqual(run(resumed, "incremental", until=TOMORROW), 0)
            transport.interrupt = True
            with self.assertRaisesRegex(RuntimeError, "HTTP 503"):
                run(resumed, "incremental", until=EXTENDED)
            self.assertEqual(transport.interrupted_job_pages, 4)
            with duckdb.connect(str(resumed), read_only=True) as connection:
                watermark, pending_end = connection.execute(
                    "select complete_through, pending_end from ingestion.progress"
                ).fetchone()
                self.assertEqual((watermark, pending_end), (TOMORROW, EXTENDED))
                for table in ("runs", "attempts", "jobs"):
                    self.assertEqual(connection.execute(f"select distinct run_id from raw.{table} order by 1").fetchall(),
                                     [(101,), (102,), (103,)])
            with self.assertRaisesRegex(ValueError, "Finish the pending"):
                run_pipeline(ROOT / "data" / "pilot", partial_kpi, resumed)
            self.assertFalse(partial_kpi.exists())
            with self.assertRaisesRegex(ValueError, "Resume the pending"):
                run(resumed, "incremental", until=EXTENDED + SECOND)
            transport.interrupt = False
            transport.attempt_calls.clear()
            self.assertEqual(run(resumed, "incremental"), 1)
            self.assertEqual(transport.attempt_calls, [(104, 1)])

            transport.outcomes[101].append("success")
            final_end = EXTENDED + timedelta(days=1)
            self.assertEqual(run(resumed, "incremental", until=final_end), 0)
            self.assertEqual(run(resumed, "backfill", START, TOMORROW), 1)
            transport.attempt_calls.clear()
            self.assertEqual(run(resumed, "backfill", START, TOMORROW), 0)
            self.assertEqual(transport.attempt_calls, [])
            with duckdb.connect(str(resumed), read_only=True) as connection:
                self.assertEqual(connection.execute("select complete_through from ingestion.progress").fetchone(),
                                 (final_end,))
            self.assertEqual(run(rebuilt, "rebuild", START, final_end), 4)

            snapshots = []
            for source, output_name in [(resumed, "resumed-kpi"), (rebuilt, "rebuilt-kpi")]:
                output = root / f"{output_name}.duckdb"
                run_pipeline(ROOT / "data" / "pilot", output, source)
                with duckdb.connect(str(output), read_only=True) as result:
                    tables = {"raw.runs": "fixture, run_id", "raw.attempts": "fixture, run_id, run_attempt",
                              "raw.jobs": "fixture, run_id, run_attempt, job_id",
                              "analytics.run_recovery": "fixture, run_id", "analytics.recovery_rate": "fixture"}
                    snapshots.append({
                        table: result.execute(f"select * from {table} order by {keys}").fetchall()
                        for table, keys in tables.items()
                    })
            self.assertEqual(snapshots[0], snapshots[1])
            self.assertEqual([len(snapshots[0][f"raw.{table}"]) for table in ("runs", "attempts", "jobs")],
                             [4, 5, 10])
            kpi = snapshots[0]["analytics.recovery_rate"][0]
            self.assertEqual(kpi[4:], (4, 2, 1, 0.5))
            print("Resumed backfill matches full rebuild: 4 run keys, 5 attempt keys, 10 job keys; "
                  "4 runs, 2 initially failed, 1 recovered (50.0%).")


if __name__ == "__main__":
    unittest.main()
