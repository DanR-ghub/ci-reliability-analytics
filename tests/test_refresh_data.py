import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from refresh_data import project_numbers, summary


class RefreshDataTests(unittest.TestCase):
    def test_the_pull_request_lists_the_new_weeks_and_what_changed(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "report_projects.csv").write_text(
                "repository,project,first_day,last_day,listed_runs,all_jobs_read\n"
                "a/one,One,2026-09-28,2026-11-29,1200,true\n", encoding="utf-8")
            (folder / "report_failed_runs.csv").write_text(
                "repository,run_id,rerun,recovered\n"
                "a/one,1,true,true\na/one,2,true,false\na/one,3,false,false\na/one,4,false,false\n", encoding="utf-8")
            after = project_numbers(folder)
        self.assertEqual(after["a/one"], {"name": "One", "last_day": "2026-11-29", "runs": 1200,
                                          "failed": 4, "rerun": 2, "recovered": 1})
        before = {"a/one": {**after["a/one"], "last_day": "2026-11-22", "runs": 100, "failed": 2, "rerun": 1,
                            "recovered": 1}}
        text = summary([Path("data/raw/a-one/2026-11-23--2026-11-30")], before, after)
        self.assertIn("adds the pull request runs of 2026-11-23 to 2026-11-29, in 1 new folders", text)
        self.assertIn("| One | 2026-11-22 → 2026-11-29 | 100 → 1,200 | 2 → 4 | 50% → 50% | 100% → 50% |", text)


if __name__ == "__main__":
    unittest.main()
