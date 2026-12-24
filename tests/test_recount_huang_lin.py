import csv
import gzip
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rerun_study"))

from recount_huang_lin import LISTS, count_reruns, read_runs  # noqa: E402


class RecountHuangLinTests(unittest.TestCase):
    def test_only_runs_whose_first_attempt_failed_count(self):
        first = [
            (1, "pull_request", "success", ["failure", "success"]),
            (2, "push", "success", ["failure", "failure", "success"]),
            (3, "push", "failure", ["failure", "failure", "failure", "failure"]),
            # A third rerun after a canceled one does not count as a third rerun after two failures.
            (4, "push", "success", ["failure", "cancelled", "failure", "success"]),
            (5, "pull_request", "success", ["action_required", "success"]),
            (6, "push", "success", ["success", "success"]),
            (7, "push", "success", []),
        ]
        other = [(8, "pull_request", "failure", ["failure", "failure"])]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "runs.csv.gz"
            with gzip.open(path, "wt", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["repo path", *LISTS.values()])
                # The file lists some runs twice.
                for project, rows in (("a/a", first), ("a/a", first[:1]), ("b/b", other)):
                    writer.writerow([project, *([row[i] for row in rows] for i in range(4))])
            counts = count_reruns(read_runs(path))
        self.assertEqual({
            "published": [7, 9], "waited_for_approval": 1, "unknown_attempts": 1,
            "failed_first": [3, 5], "failed_first_projects": 2,
            "pull_requests": [1, 2], "pull_request_projects": 2,
            "by_rerun_number": [[1, 5], [1, 2], [0, 1]],
            # Only a/a has a third rerun: 1 of 4 first and 1 of 2 second reruns succeeded there.
            "shares_in_projects_with_thirds": [0.25, 0.5, 0.0],
        }, counts)


if __name__ == "__main__":
    unittest.main()
