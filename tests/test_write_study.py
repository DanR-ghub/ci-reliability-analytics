import csv
import re
import sys
import unittest
from datetime import date
from html import escape
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import jinja2  # noqa: E402
import study_figures as charts  # noqa: E402
import write_study  # noqa: E402

DATABASE = ROOT / "data/local/rerun-study.duckdb"


def figure(chart, table):
    return f'<figure class="figure" data-figure="test"><figcaption>Test</figcaption>{chart}{table}</figure>'


class NumberTests(unittest.TestCase):
    def test_the_interval_of_independent_runs(self):
        # 125 of 142 runs of Trino in the original window.
        low, high = write_study.wilson(125, 142)
        self.assertEqual((82, 92), (round(low * 100), round(high * 100)))

    def test_p_values_read_in_both_languages(self):
        en, pl = write_study.Formats("en"), write_study.Formats("pl")
        self.assertEqual(["0.076", "1.000", "&lt;0.001"], [en.p_value(p) for p in (0.0764749, 1.0, 0.00078)])
        self.assertEqual(["0,076", "&lt;0,001"], [pl.p_value(p) for p in (0.0764749, 0.00078)])

    def test_numbers_follow_the_language(self):
        en, pl = write_study.Formats("en"), write_study.Formats("pl")
        day = date(2026, 11, 22)
        self.assertEqual(["15,521", "5,611", "8.3%", "November 22, 2026", "three"],
                         [en.number(15521), en.number(5611), en.share(0.0834), en.day(day), en.words(3)])
        # Polish groups the thousands with a space only from 10 000 and writes a decimal comma.
        self.assertEqual(["15 521", "5611", "8,3%", "22 listopada 2026", "trzy"],
                         [pl.number(15521), pl.number(5611), pl.share(0.0834), pl.day(day), pl.words(3)])


class RandomJobTests(unittest.TestCase):
    def test_jobs_with_the_same_number_of_random_failures_are_sorted_by_name(self):
        import duckdb

        jobs = [("Windows / test", 133), ("Linux / test", 133), ("Build", 20)]
        for rows in (jobs, jobs[::-1]):
            with duckdb.connect() as db:
                db.execute("create schema analytics")
                db.execute("create table analytics.rerun_random_failure_jobs "
                           "(repository varchar, job_group varchar, random_failures bigint)")
                db.executemany("insert into analytics.rerun_random_failure_jobs values ('python/cpython', ?, ?)", rows)
                self.assertEqual([{"repository": "python/cpython", "jobs": 3, "failures": 286,
                                   "top_job": "Linux / test", "top_failures": 133}],
                                 write_study.records(db, write_study.RANDOM_JOBS))


class FigureTests(unittest.TestCase):
    def test_a_chart_that_matches_its_table_passes(self):
        chart = charts.dots([("One", 0.5, 0.4, 0.6, "50%")], 1.0, [(0, "0%"), (1, "100%")], "Recovery")
        table = charts.data_table(["Project", "Recovery", "Interval"],
                                  [["One", ("50%", 0.5), ("40–60%", "0.400000|0.600000")]], "Numbers")
        self.assertEqual(["test"], charts.check_figures(figure(chart, table)))

    def test_a_chart_value_missing_from_its_table_stops_the_build(self):
        chart = charts.bars([("One", 120, "120")], 200, [(0, "0"), (200, "200")], "Runs")
        table = charts.data_table(["Project", "Runs"], [["One", ("121", 121)]], "Numbers")
        with self.assertRaisesRegex(ValueError, "draws"):
            charts.check_figures(figure(chart, table))

    def test_a_chart_row_missing_from_its_table_stops_the_build(self):
        chart = charts.dumbbells([("One", 0.1, 0.2, "10% → 20%")], 1.0, [(0, "0%"), (1, "100%")], "Rate")
        table = charts.data_table(["Project", "Rate"], [["Two", ("10%", 0.1)]], "Numbers")
        with self.assertRaisesRegex(ValueError, "no such row"):
            charts.check_figures(figure(chart, table))


class FieldTests(unittest.TestCase):
    def check(self, template, values, fixed):
        env = jinja2.Environment(loader=jinja2.DictLoader({"study.xx.html": template}))
        values, fixed = write_study.Tracked(values), write_study.Tracked(fixed)
        env.from_string(template).render(F=fixed, **values)
        write_study.check_fields("xx", env, values, fixed)

    def test_every_field_is_used(self):
        self.check("{{ runs }} runs since {{ F.start }}", {"runs": 3}, {"start": "June"})

    def test_an_unused_field_stops_the_build(self):
        with self.assertRaisesRegex(ValueError, "does not use failed"):
            self.check("{{ runs }} runs", {"runs": 3, "failed": 1}, {})

    def test_an_unused_fixed_number_stops_the_build(self):
        with self.assertRaisesRegex(ValueError, "does not use F.pairs"):
            self.check("{{ runs }} runs", {"runs": 3}, {"pairs": 20})

    def test_the_text_types_no_number_by_hand(self):
        # Only the issue numbers and the confidence level of the intervals are written out.
        for language in write_study.LANGUAGES:
            self.assertEqual(["#102", "#78", "95%"], write_study.stray_digits(language), language)

    def test_numbers_written_as_words_were_read(self):
        # Each of these was read: the design of the study (ten projects, six months, the three projects of the
        # first study, the last four weeks of a rule, a test quiet for one to two weeks, two months or two projects that
        # are compared), the two errors in the main results and the third one, what I found on a given day (three
        # problems, three ways to estimate), a number checked twice (by dbt and by SQL), and definitions such as "more
        # than half of the time" or the third rerun. The two rows and the two studies are in the table of other studies.
        # A number that the data can change, such as "three days" or "a third of its runs", belongs in a field instead.
        self.assertEqual(["four weeks", "half", "half of", "six months", "ten open-source",
                          "ten projects", "ten well-known", "third", "third one", "three problems", "three projects",
                          "three things", "three ways", "twice", "twice can", "two 95", "two apart", "two errors", "two had",
                          "two mistakes", "two months", "two parts", "two projects", "two rates", "two rows", "two studies",
                          "two weeks"],
                         write_study.stray_number_words("en"))
        # The same in Polish, plus vague words such as "kilka" (a few) and "dwa razy" (twice).
        self.assertEqual(["czterech tygodni", "czterech tygodniach", "dwa błędy", "dwa odsetki", "dwa pierwsze", "dwa razy", "dwie części",
                          "dwoma błędami", "dwóch", "dwóch błędów", "dziesięciu projektach",
                          "dziesięciu projektów", "dziesięć projektów", "dziesięć znanych",
                          "kilka otwartych", "kilku innych", "kilku minutach", "połowy", "połowę",
                          "połowę czasu", "połowę tych", "sześć miesięcy", "trzech projektach", "trzech projektów", "trzy problemy", "trzy projekty",
                          "trzy pytania", "trzy sposoby"],
                         write_study.stray_number_words("pl"))

    def test_the_recommendations_read_in_polish(self):
        self.assertEqual(
            ("Najpierw napraw ten job: Linux / Electron-Smoke (wszystkie shardy)",
             "Po 457 awariach uruchomiono go ponownie i przeszedł na tym samym commicie 1383 razy, ostatnio 29 listopada."),
            write_study.translate_recommendation(
                "pl", "Fix this job first: Linux / Electron-Smoke (all shards)",
                "It ran again after 457 failures and passed 1,383 times on the same commit, the last time on November 29."))
        self.assertEqual(
            ("Raz automatycznie ponów joby, które padły",
             "Ludzie zwykle czekają z ponowieniem 1,7 h. Usunięcie czekania kosztuje około 1,56 USD na przebieg."),
            write_study.translate_recommendation(
                "pl", "Rerun the failed jobs once, automatically",
                "People typically wait 1.7 hours to rerun. Removing the wait costs about $1.56 per run."))

    def test_the_advice_for_bots_tests_and_jobs_to_start_with_reads_in_polish(self):
        for english, polish in [
            (("Let bots rerun tests, but not builds",
              "65 of 93 bot reruns succeeded after a failed test, but only 34 of 1,222 after a failed build. "
              "The build reruns that failed again took 292 job hours."),
             ("Niech boty ponawiają testy, ale nie buildy",
              "Udane ponowienia przez boty: 65 z 93 po awarii testu, ale tylko 34 z 1222 po awarii buildu. "
              "Ponowienia buildów, które znowu padły, zajęły 292 h pracy jobów.")),
            (("Fix this test first: TestOne",
              "It failed in 28 runs of 27 pull requests since September 17, the last time on December 12."),
             ("Najpierw napraw ten test: TestOne",
              "Padł w 28 przebiegach z 27 pull requestów od 17 września, ostatnio 12 grudnia.")),
            (("Fix this test first: TestTwo",
              "It failed in 27 runs of 23 pull requests in the four weeks to December 13, the last time on December 13."),
             ("Najpierw napraw ten test: TestTwo",
              "Padł w 27 przebiegach z 23 pull requestów w czterech tygodniach do 13 grudnia, ostatnio 13 grudnia.")),
            (("Start with this job: linux / test (all shards)",
              "It had 11 of the 68 random failures in the four weeks to September 20."),
             ("Zacznij od tego joba: linux / test (wszystkie shardy)",
              "Miał 11 z 68 losowych awarii w czterech tygodniach do 20 września.")),
            (("Start with this job: build", "It had 9 of the 20 random failures, the last one on May 3."),
             ("Zacznij od tego joba: build", "Miał 9 z 20 losowych awarii, ostatnią 3 maja.")),
        ]:
            self.assertEqual(polish, write_study.translate_recommendation("pl", *english))

    def test_a_recommendation_without_a_polish_text_stops_the_build(self):
        with self.assertRaisesRegex(ValueError, "No Polish text"):
            write_study.translate_recommendation("pl", "Pin the toolchain", "It changed twice.")

    def test_every_fixed_number_names_its_source(self):
        fixed = write_study.read_fixed()
        self.assertIn("unstarted_removed", fixed)
        self.assertIsInstance(fixed["gate_day"], date)


class GeneratedPartTests(unittest.TestCase):
    start, end = write_study.GENERATED.format("readme.en.md"), write_study.GENERATED_END

    def test_only_the_text_between_the_comments_changes(self):
        text = f"# Title\n\n{self.start}\nOld 58%\n\n{self.end}\nBy hand\n"
        new = write_study.replace_generated(text, "readme.en.md", "New 60%\n")
        self.assertEqual(text.replace("Old 58%", "New 60%"), new)
        self.assertEqual(new, write_study.replace_generated(new, "readme.en.md", "New 60%\n"))

    def test_a_document_without_its_comments_stops_the_build(self):
        for text in ("58%", self.start + "58%", "58%" + self.end, self.end + self.start, (self.start + self.end) * 2):
            with self.assertRaisesRegex(ValueError, "one generated part from readme.en.md"):
                write_study.replace_generated(text, "readme.en.md", "60%")

    def test_the_period_names_each_year_once(self):
        days = write_study.Formats("en").days
        self.assertEqual("June 1 to December 6, 2026", days(date(2026, 6, 1), date(2026, 12, 6)))
        self.assertEqual("June 1, 2026 to January 3, 2027", days(date(2026, 6, 1), date(2027, 1, 3)))


class StudyLinkTests(unittest.TestCase):
    def test_the_report_links_to_the_study_only_when_it_is_written(self):
        import write_site

        link = '<a class="study-link" href="{}study.html">'
        self.assertIn(link.format(""), write_site.page("Report", "", "", study=True))
        self.assertIn(link.format("../"), write_site.page("Runs", "", "", depth=1, study=True))
        self.assertNotIn("study-link", write_site.page("Report", "", ""))
        # The study itself has its contents in the menu instead.
        self.assertNotIn("study-link", write_site.page("Study", "", "", nav="<a href='#summary'>Summary</a>", study=True))

    def test_only_the_study_marks_the_section_being_read(self):
        import write_site

        self.assertIn('src="study.js?v=', write_site.page("Study", "", "", nav="<a href='#summary'>Summary</a>"))
        self.assertNotIn("study.js", write_site.page("Report", "", "", script=True))
        self.assertNotIn("study.js", write_site.page("Runs", "", "", depth=1))


@unittest.skipUnless(DATABASE.exists(),"The database from scripts/run_rerun_kpis.py is needed for the whole write-up")
class WriteUpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import duckdb
        import write_site

        with duckdb.connect(str(DATABASE), read_only=True) as db, duckdb.connect() as gold:
            db.execute("set timezone = 'UTC'")
            gold.execute("set timezone = 'UTC'")
            projects = write_site.rows(db, (ROOT / "powerbi/validation/rerun-study.sql").read_text(encoding="utf-8"))
            write_site.read_report_tables(gold, write_site.GOLD)
            cls.pages, _, cls.data = write_study.build(gold, db, projects)

    def test_every_figure_is_drawn_once_in_order(self):
        for language, html in self.pages.items():
            self.assertEqual(sorted(write_study.FIGURES), charts.check_figures(html), language)
            positions = [html.index(f'id="fig-{name}"') for name in write_study.FIGURES]
            self.assertEqual(sorted(positions), positions, language)

    def test_the_control_queries_give_the_same_numbers_in_every_time_zone(self):
        import duckdb

        for name in ("rerun-study", "rerun-trend", "rerun-causes"):
            query = (ROOT / f"powerbi/validation/{name}.sql").read_text(encoding="utf-8")
            results = []
            for zone in ("UTC", "Europe/Warsaw", "America/Los_Angeles"):
                with duckdb.connect(str(DATABASE), read_only=True) as db:
                    db.execute(f"set timezone = '{zone}'")
                    results.append(db.execute(query).fetchall())
            self.assertEqual(results[0], results[1], name)
            self.assertEqual(results[0], results[2], name)

    def test_the_advice_is_in_the_order_of_the_rules(self):
        with (ROOT / "data/gold/report_recommendations.csv").open(encoding="utf-8", newline="") as file:
            rules = sorted(csv.DictReader(file), key=lambda row: (row["repository"], int(row["priority"])))
        table = self.pages["en"].split('id="tab-recommendations"')[1].split("</table>")[0]
        for repository, rows in groupby(rules, key=lambda row: row["repository"]):
            positions = [table.index(escape(row["reason"])) for row in rows]
            self.assertEqual(sorted(positions), positions, repository)
        projects = re.findall(r'<th scope="row">([^<]*)</th>', table)
        self.assertEqual(sorted(projects, key=str.lower), projects)
        self.assertEqual(len(rules), len(projects))

    def test_contents_list_every_section(self):
        for language, html in self.pages.items():
            ids = [anchor for anchor, _ in write_study.contents(html)]
            self.assertEqual(["summary", "question", "road", "data", "method", "results", "errors", "learned",
                              "recommendations", "limits", "next", "appendix"], ids, language)

    def test_both_languages_have_the_same_anchors(self):
        # The language switch keeps the section being read, so every anchor of one version is in the other.
        anchors = {language: set(re.findall(r'id="([^"]+)"', html)) for language, html in self.pages.items()}
        self.assertEqual(anchors["en"], anchors["pl"])

    def test_the_summary_of_the_report_says_what_the_study_says(self):
        # Every number in the main findings of the report is in the summary of the English write-up.
        summary = write_study.summary(self.data, study=True)
        study = self.pages["en"].split('<h2 id="question">')[0]
        numbers = re.findall(r"\$?\d[\d,.]*%?", re.sub(r"<[^>]+>", " ", summary))
        self.assertGreaterEqual(len(numbers), 10)
        for number in numbers:
            self.assertIn(number.rstrip(".,"), study)
        self.assertIn('href="study.html"', summary)
        self.assertNotIn('href="study.html"', write_study.summary(self.data, study=False))

    def test_the_documents_hold_the_numbers_of_the_current_data(self):
        env, _ = write_study.environment("en")
        for name, template in write_study.DOCUMENTS.items():
            text = (ROOT / name).read_text(encoding="utf-8")
            generated = env.get_template(template).render(**self.data)
            self.assertEqual(text, write_study.replace_generated(text, template, generated), name)

    def test_both_languages_show_the_same_numbers_in_the_tables(self):
        # The Polish page writes 9 570 and 77,6%, the English 9,570 and 77.6%, so only the digits are compared.
        digits = lambda html: [re.sub(r"\D", "", cell) for cell in re.findall(r"<td[^>]*>([^<]*)</td>", html)]
        self.assertEqual(digits(self.pages["en"]), digits(self.pages["pl"]))


if __name__ == "__main__":
    unittest.main()
