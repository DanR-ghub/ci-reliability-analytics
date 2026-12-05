# Browser report

The [browser report](https://danr-ghub.github.io/ci-reliability-analytics/) shows the main results of the rerun study without Windows or Power BI Desktop. It works on a phone and with a keyboard.

## What it shows

| Section | What it shows |
| --- | --- |
| Results | How many failed runs were rerun and turned green in each project, whether a second rerun helps, and who started the reruns. |
| Cost of reruns | The estimated cost of reruns at GitHub list prices, and the job hours on the projects' own machines. |
| Random failures | How often job failures passed on the same commit, and the job with the most random failures in each project. |
| Recommendations | What each project should do, and a link to the page with its numbers. |
| Run evidence | One page for each project with every failed run that was rerun, and a link to the run on GitHub. |

The Power BI report has more detail, for example the reruns and jobs of each run, and the ten jobs that start again most often.

## Why GitHub Pages

I needed a free way to publish the results that anyone can open from a link.

- **GitHub Pages** is free for public repositories and serves the files from this repository. Each change goes through the same pull request and check as the rest of the code.
- **Power BI Publish to web** needs a Power BI work or school account, and an administrator has to allow public embed codes. I do not want the report to depend on a tenant setting.
- **A Python dashboard**, for example Streamlit, needs a server that runs all the time. The results change only when I collect new data, so plain HTML files are enough.

The site has no JavaScript and loads no files from other servers.

## How the numbers match the Power BI report

[write_site.py](../scripts/write_site.py) reads the same DuckDB database as the Power BI export. The project numbers come from [rerun-study.sql](../powerbi/validation/rerun-study.sql), the query that [rerun-study.dax](../powerbi/validation/rerun-study.dax) checks against the report. The 95% interval uses the same Wilson formula as the `Recovery Interval` measure. A test compares it with the intervals that the report shows.

## Rebuild the site

Run these commands from the repository root after the [rebuild of the report data](power-bi-kpi.md#rebuild-the-data):

```console
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
python scripts/write_site.py data/local/rerun-study.duckdb
```

The script writes `site/index.html` and one page for each project in `site/runs`. The colors and layout are in `site/style.css`, which I edit by hand. Pull requests that change the data or the script rebuild the site and fail if the pages differ from the files in the repository. After a merge to `main`, the [Browser report workflow](../.github/workflows/pages.yml) publishes the `site` folder.
