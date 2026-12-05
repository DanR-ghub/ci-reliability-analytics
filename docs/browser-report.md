# Browser report

The [browser report](https://danr-ghub.github.io/ci-reliability-analytics/) shows the main results of the rerun study without Windows or Power BI Desktop. It works on a phone and with a keyboard.

## What it shows

| Page | What it shows |
| --- | --- |
| Results | How many failed runs were rerun and turned green in each project, whether a second rerun helps, and who started the reruns. |
| Cost of reruns | The estimated cost of reruns at GitHub list prices, the job hours on the projects' own machines, and the jobs that start again most often. |
| Random failures | How often job failures passed on the same commit, and the job with the most random failures in each project. |
| Recommendations | What each project should do, and a link to the page with its numbers. |
| Run evidence | The failed runs that were rerun, newest first, with a link to each run on GitHub. One page for each project lists all of its runs. |

## How it works like the Power BI report

- **Pages.** The menu on the left opens one page at a time, like the pages of the Power BI report. On a phone the header stays at the top, and the pages open from the menu button on its right.
- **Filters.** A project and a period, by month. Every number, chart, and table follows them, on every page.
- **Highlight.** A click on a project in a chart or a table highlights it on every page, like cross-highlighting in Power BI. The tiles, the recommendations, and the list of runs then show only that project. A second click or Escape clears it.
- **The same rules for small groups.** The charts hide second reruns under 25, and fewer than 10 runs rerun by people or by bots, also after filtering. The jobs that start again most often need 100 partial reruns. The table shows the top job of each project, or the top ten of a selected or highlighted project.
- **A link to share.** The address keeps the page, the filters, and the highlighted project.

Some things are only in the Power BI report: the reruns and jobs of each run, and drill-through between pages. The recommendations come from all the data, so the filters do not change them.

## Why GitHub Pages

I needed a free way to publish the results that anyone can open from a link.

- **GitHub Pages** is free for public repositories and serves the files from this repository. Each change goes through the same pull request and check as the rest of the code.
- **Power BI Publish to web** needs a Power BI work or school account, and an administrator has to allow public embed codes. I do not want the report to depend on a tenant setting.
- **A Python dashboard**, for example Streamlit, needs a server that runs all the time. The browser can filter 16,092 runs by itself, so static files are enough.

The page loads no files from other servers. Without JavaScript it still shows the full report for all projects on one long page, only without the filters.

## How the numbers match the Power BI report

[write_site.py](../scripts/write_site.py) reads the [report tables](data-architecture.md#report-tables) in `data/gold`, the same CSV files as the Power BI report, and writes one row for each failed run to `site/data.json`, about 100 KB after compression. [app.js](../site/app.js) computes every number from these rows, both in the browser and in Node.js, which writes the first view of `index.html`.

Before it writes the page, `write_site.py` asks `app.js` for the numbers of every project and compares them with [rerun-study.sql](../powerbi/validation/rerun-study.sql), the query that [rerun-study.dax](../powerbi/validation/rerun-study.dax) checks against the report. If any number differs, the script stops. The 95% interval uses the same Wilson formula as the `Recovery Interval` measure, and tests check the filters and the rules for small groups.

## Rebuild the site

You need Python and [Node.js](https://nodejs.org/) 20 or newer. Run these commands from the repository root after the [rebuild of the report data](power-bi-kpi.md#rebuild-the-data):

```console
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
python scripts/export_report_data.py data/local/rerun-study.duckdb
python scripts/write_site.py data/local/rerun-study.duckdb
```

`write_site.py` reads the data from `data/gold` and needs the database only for the check against `rerun-study.sql`. Use `--data` to read the CSV files from another folder. The script writes `site/data.json`, `site/index.html`, and one page for each project in `site/runs`. I edit `site/app.js`, `site/header.js`, and `site/style.css` by hand. Pull requests that change the data, the models, or the site rebuild it and fail if the files differ from the ones in the repository. After a merge to `main`, the [Browser report workflow](../.github/workflows/pages.yml) publishes the `site` folder.

To try the page locally, serve the folder, because browsers do not load `data.json` from a file:

```console
python -m http.server 8000 --directory site
```
