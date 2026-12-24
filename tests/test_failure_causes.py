"""The rules that find the cause of a failure in a job log. The lines are shortened from real logs."""

import unittest

from rerun_study.failure_causes import MOST_TESTS, clean, read_log

STAMP = "2026-12-01T10:00:00.1234567Z "


def log(*lines):
    return "".join(f"{STAMP}{line}\n" for line in lines).encode()


class FailureCauseTests(unittest.TestCase):
    def test_names_the_failed_test(self):
        cases = [
            (["--- FAIL: TestUpgrade (79.62s)", "    --- FAIL: TestUpgrade/2.3 (54.13s)"], "TestUpgrade/2.3"),
            (["=== FAIL: daemon/libnetwork TestDNSOptions (0.03s)"], "TestDNSOptions"),
            (["[ERROR] io.netty.handler.ipfilter.IpSubnetFilterTest.testRule -- Time elapsed: 0.014 s <<< ERROR!"],
             "IpSubnetFilterTest.testRule"),
            (["FAILED tests/test_dags.py::TestDags::test_run - AssertionError"], "tests/test_dags.py::TestDags::test_run"),
            (["//packages/core:test    (1/9 cached) TIMEOUT in 6 out of 9 in 304.9s"], "//packages/core:test"),
            ([" FAIL  src/Filter.test.tsx > Filter > shows all rows"], "src/Filter.test.tsx › Filter › shows all rows"),
            (["  1 failing", "", "  1) Copilot SDK", "       keeps the canvas open:", "     AssertionError: no"],
             "Copilot SDK › keeps the canvas open"),
            (["  [FAIL] [k8s.io] Streaming [It] runtime should support exec [Conformance]",
              "--- FAIL: TestCRISuite (271.30s)"], "[k8s.io] Streaming runtime should support exec"),
            (["test tunnels::tests::waits_for_the_remote ... FAILED", "test tunnels::tests::other ... ok"],
             "tunnels::tests::waits_for_the_remote"),
            (["note: test exited abnormally; to see the full output pass --no-capture to the harness.",
              "test runner::tests::test_waiting ..."], "runner::tests::test_waiting"),
            (["panic: Log in goroutine after TestPull/Slow has completed: failed to finish"], "TestPull/Slow"),
            (["[ERROR] testDelete(HiveEnvironment) (HiveEnvironment)",
              "\tat io.trino.tests.product.hive.TestHiveTable.lambda$testDelete$0(TestHiveTable.java:1878)",
              "\tat io.trino.tests.product.hive.TestHiveTable.testDelete(TestHiveTable.java:1877)"],
             "TestHiveTable.testDelete"),
            # A test that runs with several values is listed without its name.
            (["[ERROR] [2] format = ORC (HiveEnvironment)",
              "\tat io.trino.tests.product.hive.TestHiveFormats.testStruct(TestHiveFormats.java:437)"],
             "TestHiveFormats.testStruct"),
            (["  1 failed", "    [webkit] › tests/backfill.spec.ts:225:5 › Backfill › cannot be resumed", "  1 flaky",
              "    [webkit] › tests/backfill.spec.ts:88:7 › Backfill › shows all rows", "  136 passed (18.7m)"],
             "tests/backfill.spec.ts › Backfill › cannot be resumed"),
        ]
        for lines, name in cases:
            with self.subTest(name):
                self.assertEqual(
                    {"cause": "test", "pull_request": None, "failed_tests": 1, "tests": [name]},
                    read_log(log(*lines, "##[error]Process completed with exit code 1.")))

    def test_only_the_last_result_counts_when_tests_run_again(self):
        cpython = log(
            "== Tests result: FAILURE ==", "", "2 tests failed:", "    test_shutil", "    test_ssl", "",
            "== Tests result: FAILURE then FAILURE ==", "", "1 test failed:", "    test_ssl", "")
        next_js = log(
            "  ● router › scrolls", "test/a.test.ts finished on retry 1/2 in 12.0s",
            "test/b.test.ts failed to pass within 2 retries")
        self.assertEqual(["test_ssl"], read_log(cpython)["tests"])
        self.assertEqual(["test/b.test.ts"], read_log(next_js)["tests"])

    def test_many_failed_tests_are_one_problem(self):
        result = read_log(log(*(f"--- FAIL: Test{i} (0.00s)" for i in range(MOST_TESTS + 1))))
        self.assertEqual(("test", MOST_TESTS + 1, []), (result["cause"], result["failed_tests"], result["tests"]))

    def test_finds_the_other_causes(self):
        cases = [
            ("curl: (22) The requested URL returned error: 504", "download"),
            ("    429: Too Many Requests", "download"),
            ("HTTPError: Response code 403 (Forbidden) for https://github.com/electron/electron/releases", "download"),
            ("npm ERR! code E404", "download"),
            ("npm error code E404", "download"),
            ("curl: (92) HTTP/2 stream 1 was not closed cleanly: INTERNAL_ERROR (err 2)", "download"),
            ("Error fetching release: Request failed with status code 504", "download"),
            ("Internal Error: Error when performing the request to https://registry.yarnpkg.com/yarn.tgz", "download"),
            ("    | TimeoutError", "timeout"),
            ("ContainerLaunchException: Timed out waiting for log output matching '.*success.*'", "timeout"),
            ("Could not download the pnpm 12.9.1 binary: Could not reach https://registry.npmjs.org", "download"),
            ("java.io.IOException: Server returned HTTP response code: 429 for URL: https://repo1.maven.org", "download"),
            ("Warning: An error occurred while preparing SDK package Android Emulator: Premature EOF.", "download"),
            ("fatal: unable to access 'https://github.com/apache/airflow/': server certificate failed", "download"),
            ("curl: (56) Connection died, tried 5 times before giving up", "download"),
            ("Error: ERR_PNPM_NO_MATURE_MATCHING_VERSION", "download"),
            ("##[error]Failed to FinalizeArtifact: Failed request: (403) Forbidden", "download"),
            ("     | WSL smoke command timed out after 300 seconds.", "timeout"),
            ('ERROR: "eslint" exited with 137.', "machine"),
            ("##[error]The action 'Run smoke tests' has timed out after 20 minutes.", "timeout"),
            ("##[error]Process completed with exit code 137.", "machine"),
            ("error C1083: Cannot open include file: 'tcl.h'", "unknown"),
            # Tests of containerd stop containers on purpose.
            ('level=debug msg="receive exit event: PID 174570 exit with code 137"', "unknown"),
            # A script printed in the log is not a failed download.
            ('  echo "Download failed after 3 attempts" >&2', "unknown"),
        ]
        for line, cause in cases:
            with self.subTest(cause):
                self.assertEqual(cause, read_log(log(line, "##[error]Process completed with exit code 1."))["cause"])

    def test_a_lost_machine_comes_before_the_tests_it_stopped(self):
        stopped = log("--- FAIL: TestUpgrade (79.62s)", "##[error]AWS interrupted the EC2 Spot instance running this job.")
        self.assertEqual({"cause": "machine", "pull_request": None, "failed_tests": 0, "tests": []}, read_log(stopped))

    def test_a_download_that_worked_in_the_end_is_not_the_cause(self):
        early = ["curl: (22) The requested URL returned error: 504"] + ["downloaded and built the next part"] * 1_000
        self.assertEqual("unknown", read_log(log(*early, "##[error]Process completed with exit code 1."))["cause"])

    def test_a_file_that_a_build_could_not_find_is_not_a_download(self):
        lines = '[ERROR] Could not resolve "/tmp/missing-src/webview.ts"', 'ERROR: "eslint" exited with 137.', "##[error]exit code 1"
        self.assertEqual("machine", read_log("\n".join(lines))["cause"])
        self.assertEqual("download", read_log("Could not resolve org.junit:junit-bom:5.13.4\n##[error]exit code 1")["cause"])

    def test_a_hook_of_the_root_suite_is_not_a_test(self):
        hook = log("  1 failing", "", '  1) "before all" hook in "{root}":', "     TypeError: no",
                   "fatal: Could not resolve host: github.com", "##[error]Process completed with exit code 255.")
        self.assertEqual("download", read_log(hook)["cause"])

    def test_reads_the_pull_request_and_removes_what_github_adds(self):
        self.assertEqual(123, read_log(log("HEAD is now at refs/remotes/pull/123/merge"))["pull_request"])
        self.assertEqual("red\n", clean(b"\xef\xbb\xbf" + STAMP.encode() + b"\x1b[31mred\x1b[0m\r\n"))


if __name__ == "__main__":
    unittest.main()
