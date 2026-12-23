import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from write_site import steps

APP = (ROOT / "site/app.js").as_uri()
NODE = shutil.which("node")


def run(code):
    """Run JavaScript that imports site/app.js and return what it prints as JSON."""
    script = f"import * as app from {json.dumps(APP)};\n{code}"
    result = subprocess.run([NODE, "--input-type=module", "-e", script], check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def failed_run(project, day, rerun=0, recovered=0, started_by="", first=None, second=None, seconds=None,
               in_cost_period=1, usd=0.0):
    return dict(project=project, day=day, in_cost_period=in_cost_period, run_id=str(day) if rerun else "", rerun=rerun,
                recovered=recovered, seconds_to_green=seconds, started_by=started_by, first=first, second=second,
                reruns=rerun, usd=usd, priced_seconds=60 * rerun, own_seconds=0)


def dataset(runs):
    keys = runs[0].keys()
    return {
        "start": "2026-01-01", "days": 60,
        "projects": [{"repository": f"a/{name}", "name": name, "slug": name, "first": 0, "last": 59, "allJobsRead": True,
                      "fewerRuns": 1, "sample": ""} for name in ("one", "two")],
        "dailyRuns": [[0, 0, 100], [0, 40, 50], [1, 0, 10]],
        "failed": {key: [run[key] for run in runs] for key in keys},
        "jobs": ["build", "test"], "cases": {"run": [], "job": [], "passed": []}, "partialReruns": [],
        "repeatedJobs": {"partial": [], "job": []}, "recommendations": [], "numbers": "",
    }


@unittest.skipUnless(NODE, "Node.js is needed for the browser report")
class BrowserReportTests(unittest.TestCase):
    def test_interval_matches_the_power_bi_report(self):
        # VS Code, CPython, and PyTorch as the Results page shows them. Runs that fail together widen an interval, so the
        # last one is PyTorch as if all its runs were independent.
        self.assertEqual(["81–84%", "79–87%", "24–46%", "30–39%"], run("""
            console.log(JSON.stringify([app.interval(2353, 2857, 1), app.interval(859, 1026, 3.2715),
                                        app.interval(146, 429, 6.4017), app.interval(146, 429, 1)]))"""))

    def test_the_tables_use_the_interval_of_the_project(self):
        # 25 of 50 runs of one week turned green. With 4 times fewer runs, the interval is that of 12.5 runs.
        runs = [failed_run(0, 5, rerun=1, recovered=i % 2, started_by="P", seconds=60) for i in range(50)]
        for fewer, expected in ((1, "37–63%"), (4, "26–74%")):
            data = dataset(runs)
            data["projects"][0]["fewerRuns"] = fewer
            page = run(f"""
                const data = {json.dumps(data)};
                console.log(JSON.stringify(app.renderReport(data, app.initialState(data))))""")
            self.assertIn(f'<td class="num">{expected}</td>', page.split('id="results-by-project"')[1].split("</table>")[0])

    def test_filters_count_only_the_runs_in_the_period_and_project(self):
        runs = [failed_run(0, 1, rerun=1, recovered=1, started_by="P", seconds=600),
                failed_run(0, 2, rerun=1, recovered=0, started_by="P"),
                failed_run(0, 45),
                failed_run(1, 3, rerun=1, recovered=1, started_by="B", seconds=120)]
        data = json.dumps(dataset(runs))
        projects = run(f"""
            const data = {data};
            const pick = (state) => app.compute(data, {{ ...app.initialState(data), ...state }})
                .map((p) => [p.repository, p.workflowRuns, p.failed, p.rerun, p.green, p.minutesToGreen]);
            console.log(JSON.stringify([pick({{}}), pick({{ to: 31 }}), pick({{ project: "a/two" }})]))""")

        everything, january, two = projects
        self.assertEqual([["a/one", 150, 3, 2, 1, 10], ["a/two", 10, 1, 1, 1, 2]], everything)
        self.assertEqual([["a/one", 100, 2, 2, 1, 10], ["a/two", 10, 1, 1, 1, 2]], january)
        self.assertEqual([["a/two", 10, 1, 1, 1, 2]], two)

    def test_an_unknown_time_to_green_does_not_count_as_zero(self):
        runs = [failed_run(0, day, rerun=1, recovered=1, started_by="P", seconds=seconds)
                for day, seconds in enumerate((600, None, 1200))]
        minutes, page = run(f"""
            const data = {json.dumps(dataset(runs))};
            const state = app.initialState(data);
            console.log(JSON.stringify([app.compute(data, state)[0].minutesToGreen, app.renderReport(data, state)]))""")
        self.assertEqual(15, minutes)
        times = re.findall(r"<td[^>]*>Turned green</td><td[^>]*>(.*?)</td>", page)
        self.assertEqual(["20 min", "–", "10 min"], [re.sub("<[^>]+>", "", time) for time in times])

    def test_small_groups_are_hidden_as_in_the_power_bi_report(self):
        # 24 second reruns are too few to compare with the first rerun, and 9 bot reruns too few to compare with people.
        runs = [failed_run(0, day, rerun=1, recovered=day % 2, started_by="P", first=0, second=day % 2) for day in range(24)]
        runs += [failed_run(0, 30 + day, rerun=1, recovered=1, started_by="B", first=1, seconds=60) for day in range(9)]
        data = dataset(runs)
        shown = run(f"""
            const data = {json.dumps(data)};
            const [p] = app.compute(data, app.initialState(data));
            console.log(JSON.stringify([p.secondSuccess, p.afterBot]))""")
        self.assertEqual([None, None], shown)

        runs.append(failed_run(0, 50, rerun=1, recovered=0, started_by="B", first=0, second=0))
        data = dataset(runs)
        shown = run(f"""
            const data = {json.dumps(data)};
            const [p] = app.compute(data, app.initialState(data));
            console.log(JSON.stringify([p.secondRuns, p.secondSuccess, p.bots, p.afterBot]))""")
        self.assertEqual([25, 12 / 25, 10, 0.9], shown)

    def test_repeated_jobs_need_100_partial_reruns(self):
        runs = [failed_run(0, 1, rerun=1), failed_run(1, 2, rerun=1)]
        data = dataset(runs)
        # 100 partial reruns of the first project and 99 of the second.
        data["partialReruns"] = [0] * 100 + [1] * 99
        data["repeatedJobs"] = {"partial": list(range(60)) + list(range(10)) + [100, 101],
                                "job": [0] * 60 + [1] * 10 + [0, 0]}
        jobs = run(f"""
            const data = {json.dumps(data)};
            console.log(JSON.stringify(app.compute(data, app.initialState(data)).map((p) => p.repeatedJobs)))""")

        self.assertEqual([[{"name": "build", "count": 60, "share": 0.6}, {"name": "test", "count": 10, "share": 0.1}], []], jobs)

    def test_the_causes_leave_out_failures_without_a_log(self):
        runs = [failed_run(0, 1, rerun=1), failed_run(1, 2, rerun=1)]
        data = dataset(runs)
        # [project, cause, failures]: 3 tests, 1 download, and 10 failures without a log in the first project. The
        # second project has only failures without a log, as PyTorch, so it gets no bar.
        data["causes"] = [[0, 0, 3], [0, 1, 1], [0, 5, 10], [1, 5, 4]]
        html = run(f"""
            const data = {json.dumps(data)};
            console.log(JSON.stringify(app.renderReport(data, app.initialState(data))))""")

        self.assertIn("Test: 75% (3)", html)
        self.assertIn("Download or other server: 25% (1)", html)
        self.assertIn('data-key="why-jobs-failed-at-random:a/one"', html)
        self.assertNotIn('data-key="why-jobs-failed-at-random:a/two"', html)
        self.assertIn("two has no logs left", html)

    def test_a_cause_selected_in_the_legend_is_shown_alone_on_the_scale_of_100_percent(self):
        runs = [failed_run(0, 1, rerun=1), failed_run(1, 2, rerun=1)]
        data = dataset(runs)
        # 19 tests and 1 download in the first project, 4 downloads in the second.
        data["causes"] = [[0, 0, 19], [0, 1, 1], [1, 1, 4]]
        html = run(f"""
            const data = {json.dumps(data)};
            console.log(JSON.stringify(app.renderReport(data, {{ ...app.initialState(data), cause: "download" }})))""")

        self.assertNotIn('class="segment c0"', html)
        # The rest of each bar keeps the scale: 1 of 20 failures, then 4 of 4 with nothing left over.
        self.assertIn('<span class="segment c1" style="flex-grow:1"', html)
        self.assertIn('<span class="rest" style="flex-grow:19"><span aria-hidden="true">5%</span></span>', html)
        self.assertIn('<span class="rest" style="flex-grow:0"></span>', html)
        self.assertIn("Download or other server: 100% (4)", html)
        self.assertIn('data-cause="download" data-key="cause:download" aria-pressed="true"', html)
        self.assertIn('class="pick off" data-cause="test"', html)
        self.assertIn("Only download or other server is shown.", html)

    def test_failing_tests_show_the_top_test_of_each_project_or_ten_of_one(self):
        runs = [failed_run(0, 1, rerun=1), failed_run(1, 2, rerun=1)]
        data = dataset(runs)
        # [project, test, failed runs, pull requests, day of the last failure]
        data["failingTests"] = [[0, "first", 9, 4, 0], [0, "second", 7, 3, 1], [1, "other", 8, 5, 2]]
        html = run(f"""
            const data = {json.dumps(data)};
            const all = app.renderReport(data, app.initialState(data));
            const one = app.renderReport(data, {{ ...app.initialState(data), project: "a/one" }});
            data.failingTests = data.failingTests.filter(([project]) => project === 0);
            const none = app.renderReport(data, {{ ...app.initialState(data), focus: "a/two" }});
            console.log(JSON.stringify([all, one, none]))""")

        self.assertIn(">first<", html[0])
        self.assertIn(">other<", html[0])
        self.assertNotIn(">second<", html[0])
        # The data starts on January 1, so the first test last failed on its first day.
        self.assertIn("<td>Jan 1</td>", html[0])
        self.assertNotIn("<td>Jan 2</td>", html[0])
        self.assertIn("<td>Jan 2</td>", html[1])
        self.assertIn(">second<", html[1])
        self.assertNotIn(">other<", html[1])
        self.assertIn("No test failed at random in 5 runs of 3 pull requests", html[2])

    def test_a_click_highlights_the_project_and_filters_the_runs(self):
        runs = [failed_run(0, 1, rerun=1, recovered=1, started_by="P", seconds=600),
                failed_run(1, 2, rerun=1, recovered=0, started_by="P")]
        html = run(f"""
            const data = {json.dumps(dataset(runs))};
            console.log(JSON.stringify(app.renderReport(data, {{ ...app.initialState(data), focus: "a/two" }})))""")

        self.assertIn('class="row on" data-project="a/two"', html)
        self.assertIn('class="row dim" data-project="a/one"', html)
        self.assertIn("Failed runs that were rerun (1)", html)
        self.assertIn("https://github.com/a/two/actions/runs/2", html)
        self.assertNotIn("https://github.com/a/one/actions/runs/1", html)

    def test_the_page_reads_the_numbers_that_data_json_stores_as_differences(self):
        # Run IDs above 2**31, a step back between two projects, and only the runs that were rerun have an ID.
        ids = [24_812_926_109, 24_812_931_577, 21_400_000_001]
        runs = [failed_run(0, 1, rerun=1), failed_run(0, 2), failed_run(0, 3, rerun=1), failed_run(1, 4, rerun=1)]
        data = dataset(runs)
        del data["failed"]["run_id"]
        data["failed"]["rerun_ids"] = steps(ids)
        data["cases"] = {"run": steps([3, 0, 2]), "job": [0, 1, 0], "passed": [1, 0, 1]}
        data["partialReruns"] = steps([2, 2, 0])
        data["repeatedJobs"] = {"partial": steps([1, 0]), "job": [1, 1]}
        unpacked = run(f"""
            const data = app.unpack({json.dumps(data)});
            console.log(JSON.stringify([data.failed.run_id, data.cases.run, data.partialReruns, data.repeatedJobs.partial]))""")

        self.assertEqual([[str(ids[0]), "", str(ids[1]), str(ids[2])], [3, 0, 2], [2, 2, 0], [1, 0]], unpacked)


class RightsTests(unittest.TestCase):
    def test_every_page_names_its_author_and_the_rights(self):
        import write_site

        for html in (write_site.page("Report", "", "", script=True), write_site.page("Runs", "", "", depth=1)):
            self.assertIn("© 2026 Danylo Rohoza (DanR-ghub). All rights reserved.", html)
            self.assertIn("/blob/main/LICENSE", html)
        # The published pages are built with the same footer.
        for path in [ROOT / "site/index.html", *ROOT.glob("site/study.html"), *sorted((ROOT / "site/runs").glob("*.html"))]:
            self.assertIn(write_site.RIGHTS, path.read_text(encoding="utf-8"), path.name)
        # The Polish write-up says the same in Polish.
        for path in ROOT.glob("site/pl/study.html"):
            self.assertIn(write_site.UI["pl"]["rights"], path.read_text(encoding="utf-8"))


class SharedLinkTests(unittest.TestCase):
    def test_every_page_shows_the_picture_of_the_study_in_a_shared_link(self):
        import write_site

        for path in [ROOT / "site/index.html", *ROOT.glob("site/*study.html"), *ROOT.glob("site/pl/study.html")]:
            html = path.read_text(encoding="utf-8")
            self.assertIn(f'<meta property="og:image" content="{write_site.ADDRESS}preview.png">', html, path.name)
            self.assertIn('<meta name="twitter:card" content="summary_large_image">', html, path.name)

    def test_the_report_starts_with_the_main_findings(self):
        html = (ROOT / "site/index.html").read_text(encoding="utf-8")
        self.assertLess(html.index('<h1 id="title">'), html.index('class="key-findings"'))
        self.assertLess(html.index('class="key-findings"'), html.index('<aside class="about">'))


if __name__ == "__main__":
    unittest.main()
