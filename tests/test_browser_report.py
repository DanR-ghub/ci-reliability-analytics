import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from write_site import bars, table, wilson


class BrowserReportTests(unittest.TestCase):
    def test_interval_matches_the_power_bi_report(self):
        # Trino, CPython, and PyTorch as the Results page shows them.
        self.assertEqual("82–92%", wilson(125, 142))
        self.assertEqual("83–90%", wilson(257, 295))
        self.assertEqual("6–10%", wilson(57, 717))

    def test_table_aligns_only_numeric_columns(self):
        html = table("Runs", ["Run", "Result", "Reruns"], [["1", "Turned green", "2"]], numeric=[2])

        self.assertIn('<td>Turned green</td><td class="num">2</td>', html)
        self.assertIn('role="region" aria-labelledby="runs" tabindex="0"', html)

    def test_bars_name_the_series_for_screen_readers(self):
        html = bars("Who started the rerun?", [("Airflow", [0.61, None], ["61%", ""])], ["Person", "Bot"], top=1)

        self.assertIn('<span class="sr">Person: </span>61%', html)
        self.assertIn('style="width:61.0%"', html)
        self.assertNotIn("Bot: ", html)


if __name__ == "__main__":
    unittest.main()
