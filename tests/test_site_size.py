"""Keep the browser report fast on a phone: limit what a visitor downloads, compressed as GitHub Pages sends it."""

import gzip
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
# Everything the first view needs. The data grows by about 10 KB every week with the weekly refresh.
FIRST_LOAD = ["index.html", "style.css", "header.js", "app.js", "data.json"]
FIRST_LOAD_LIMIT = 500_000
# Each project page lists all runs of one project in one file.
PROJECT_PAGE_LIMIT = 100_000


def sent_size(path):
    """Bytes sent over the network, with the gzip level that web servers use by default."""
    return len(gzip.compress(path.read_bytes(), compresslevel=6))


class SiteSizeTests(unittest.TestCase):
    def test_the_first_view_stays_under_the_limit(self):
        sizes = {name: sent_size(SITE / name) for name in FIRST_LOAD}
        total = sum(sizes.values())
        details = ", ".join(f"{name} {size / 1000:.0f} KB" for name, size in sizes.items())
        self.assertLessEqual(total, FIRST_LOAD_LIMIT,
                             f"The first view sends {total / 1000:.0f} KB ({details}). Load the data in parts, for example "
                             f"the run IDs and the jobs only when a page needs them, before raising the limit of "
                             f"{FIRST_LOAD_LIMIT / 1000:.0f} KB.")

    def test_each_project_page_stays_under_the_limit(self):
        pages = sorted((SITE / "runs").glob("*.html"))
        self.assertTrue(pages)
        for page in pages:
            with self.subTest(page=page.name):
                self.assertLessEqual(sent_size(page), PROJECT_PAGE_LIMIT)


if __name__ == "__main__":
    unittest.main()
