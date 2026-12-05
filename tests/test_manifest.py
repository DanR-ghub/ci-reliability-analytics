import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from write_manifest import digest, read_manifest, verify


class ManifestTests(unittest.TestCase):
    def test_every_raw_file_is_recorded_with_its_digest(self):
        manifest = read_manifest()
        study = [ROOT / f"data/raw/study/{name}.csv" for name in ("recovery_times", "failed_jobs", "unstarted_runs")]
        raw = sorted((ROOT / "data/raw").glob("*/*/*.jsonl.gz"))
        self.assertEqual(len(raw), 40)
        for path in sorted((ROOT / "data/cohorts").glob("*.json.gz")) + raw + study:
            with self.subTest(path=path.name):
                self.assertEqual(verify(path, manifest)["sha256"], digest(path))

    def test_a_changed_or_unknown_raw_file_is_refused(self):
        name = "data/raw/study/unstarted_runs.csv"
        manifest = read_manifest()
        changed = {**manifest, name: {**manifest[name], "sha256": "0" * 64}}
        with self.assertRaisesRegex(ValueError, "changed since it was recorded"):
            verify(ROOT / name, changed)
        with self.assertRaisesRegex(ValueError, "is not in data/manifest.csv"):
            verify(ROOT / name, {})

    def test_files_outside_the_repository_are_not_checked(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "example.json.gz"
            path.write_bytes(b"")
            self.assertIsNone(verify(path, {}))


if __name__ == "__main__":
    unittest.main()
