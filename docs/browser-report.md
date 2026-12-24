# Browser report

The [browser report](https://danr-ghub.github.io/ci-reliability-analytics/) shows the main results of the rerun study without Windows or Power BI Desktop. It works on a phone and with a keyboard.

## What it shows

| Page | What it shows |
| --- | --- |
| Results | How many failed runs were rerun and turned green in each project, whether a second rerun helps, and who started the reruns. |
| Cost of reruns | The estimated cost of reruns at GitHub list prices, the job hours on the projects' own machines, and the jobs that start again most often. |
| Over time | Two charts from the month in which every project has data, as in Power BI: one line per project of the rerun rate, the recovery, or the cost per green run by month, and the estimated cost of reruns in each complete month. Below them, notes on the changes in the projects' CI and a table of every complete month. [Results over time](analysis/trends-over-time.md) explains it. |
| Random failures | How often job failures passed on the same commit, why jobs failed at random in the last four weeks, the job with the most random failures in each project, and the tests that failed at random most often, with the day of their last failure. As in Power BI, the causes and tests do not follow the date filter. |
| Recommendations | What each project should do, and a link to the page with its numbers. The projects of Microsoft, Meta, and Google open the columns of cards, and the columns end at about the same height. In each column the more important project comes first: a job to fix first, then more recommendations, then more failed runs. |
| Run evidence | The failed runs that were rerun, newest first, with a link to each run on GitHub. One page for each project lists all of its runs. |

## How it works like the Power BI report

- **Pages.** The menu on the left opens one page at a time, like the pages of the Power BI report. On a phone the header stays at the top, and the pages open from the menu button on its right.
- **Filters.** A project and a period, by month. Every number, chart, and table follows them, on every page except Recommendations.
- **Highlight.** A click on a project in a chart or a table highlights it on every page, like cross-highlighting in Power BI. The tiles and the list of runs then show only that project. A second click or Escape clears it.
- **The same rules for small groups.** The charts hide second reruns under 25, and fewer than 10 runs rerun by people or by bots, also after filtering. The jobs that start again most often need 100 partial reruns. The table shows the top job of each project, or the top ten of a selected or highlighted project.
- **A link to share.** The address keeps the page, the filters, and the highlighted project.

Some things are only in the Power BI report: the reruns and jobs of each run, and drill-through between pages. The filters do not change the recommendations, so their page has none and always shows every project.

## Why GitHub Pages

I needed a free way to publish the results that anyone can open from a link.

- **GitHub Pages** is free for public repositories and serves the files from this repository. Each change goes through the same pull request and check as the rest of the code.
- **Power BI Publish to web** needs a Power BI work or school account, and an administrator has to allow public embed codes. I do not want the report to depend on a tenant setting.
- **A Python dashboard**, for example Streamlit, needs a server that runs all the time. The browser can filter more than 40,000 failed runs by itself, so static files are enough.

The page loads no files from other servers. Without JavaScript it still shows the full report for all projects on one long page, only without the filters.

## How the numbers match the Power BI report

[write_site.py](../scripts/write_site.py) reads the [report tables](data-architecture.md#report-tables) in `data/gold`, the same CSV files as the Power BI report, and writes one row for each failed run to `site/data.json`, about 300 KB after compression. It stores run IDs and row numbers as the difference from the number before, which makes them less than half as large. [app.js](../site/app.js) computes every number from these rows, both in the browser and in Node.js, which writes the first view of `index.html`.

Before it writes the page, `write_site.py` asks `app.js` for the numbers of every project and compares them with [rerun-study.sql](../powerbi/validation/rerun-study.sql), the query that [rerun-study.dax](../powerbi/validation/rerun-study.dax) checks against the report. It does the same for every project and month of the Over time page with [rerun-trend.sql](../powerbi/validation/rerun-trend.sql). If any number differs, the script stops. It also compares the 95% interval of every project with the model [`rerun_rate_intervals`](../dbt/models/marts/rerun/rerun_rate_intervals.sql). The page calculates the interval with the same formula as the `Recovery Interval` measure, so that it works with the filters, and tests check the filters and the rules for small groups.

## Rebuild the site

You need Python and [Node.js](https://nodejs.org/) 20 or newer. Run these commands from the repository root after the [rebuild of the report data](power-bi-kpi.md#rebuild-the-data):

```console
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
python scripts/export_report_data.py data/local/rerun-study.duckdb
python scripts/write_site.py data/local/rerun-study.duckdb
```

`write_site.py` reads the data from `data/gold` and needs the database only for the check against `rerun-study.sql`. Use `--data` to read the CSV files from another folder. The script writes `site/data.json`, `site/index.html`, the full study, one page for each project in `site/runs`, and the numbers in the README and the study results. I edit `site/app.js`, `site/header.js`, and `site/style.css` by hand. Pull requests that change the data, the models, the site, or the README rebuild it and fail if the files differ from the ones in the repository. After a merge to `main`, the [Browser report workflow](../.github/workflows/pages.yml) publishes the `site` folder.

Under its title, the report shows the main findings of the study. [summary.en.html](../scripts/study/summary.en.html) writes them from the same fields as the summary of the [full study](https://danr-ghub.github.io/ci-reliability-analytics/study.html), so both say the same, and the filters do not change them. The numbers at the top of the [README](../README.md) and of the [study results](analysis/rerun-study-results.md) come from these fields too, through [readme.en.md](../scripts/study/readme.en.md) and [results.en.md](../scripts/study/results.en.md). `write_site.py` replaces only the part between two comments in each document. Before it publishes the site, the workflow runs [print_study.mjs](../scripts/print_study.mjs), which prints the study to PDF and draws `preview.png`, the picture a shared link shows, from the first figure of the study.

To try the page locally, serve the folder, because browsers do not load `data.json` from a file:

```console
python -m http.server 8000 --directory site
```

## Automatic checks

The [Site checks workflow](../.github/workflows/site-checks.yml) runs on every pull request that changes the site, the docs, or the checks themselves, and on `main` after every merge. Before I added it, I checked the layout, the keyboard, and the links by hand.

| Check | Tool | What fails it |
| --- | --- | --- |
| The report works | [Playwright](https://playwright.dev/) in Chromium, on a desktop screen and on a phone | A JavaScript error, an error in the console, or a file of the site that does not load. The tests open every page, use the filters, highlight a project, clear it with Escape, show more runs, open the pages from the menu, and open a shared address. They also measure the page: the length of every bar matches its value, the numbers on the axes of the study do not cover each other, and its tables fit on the printed page. |
| Accessibility | [axe-core](https://github.com/dequelabs/axe-core) | A problem with WCAG 2.2 level A or AA on any page of the report, in the dark and the light theme, or on any project page. |
| Links | [lychee](https://lychee.cli.rs/) | A link to a file or a heading that does not exist, in the site or in any Markdown file. Links to this repository on GitHub are checked against the files of the pull request. |
| Size | [`test_site_size.py`](../tests/test_site_size.py) | More than 500 KB for the first view, or more than 100 KB for a project page, compressed as GitHub Pages sends them. |

Links to other websites are checked every Tuesday, not in pull requests or after a merge, so that a site that is down for a moment does not fail my change. That check skips the links to runs on GitHub, more than 10,000 on the project pages, one for each failed run that was rerun, because their IDs come from the data, which the pipeline checks.

When I added the checks, axe found no problems on any page. To be sure that the check works at all, I added an image without a description and text with too little contrast to a page, and axe reported both.

The first view sent about 350 KB in the middle of December 2026, and the weekly refresh adds about 10 KB a week. Earlier that month it came close to the first limit of 400 KB. I stored the run IDs and row numbers as differences, which saved 54 KB, and raised the limit to 500 KB, which leaves about 15 weeks. Before then the report should load the data in parts, for example the run IDs and the jobs only when a page needs them.

Playwright, axe-core, and their dependencies are pinned in [`package-lock.json`](../package-lock.json), lychee by its version in the workflow, and every action by its commit. To run the browser checks locally:

```console
npm ci
npx playwright install chromium
npm run test:site
```
