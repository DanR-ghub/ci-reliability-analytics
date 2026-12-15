# CI Reliability Analytics

CI Reliability Analytics tracks failures and recovery in GitHub Actions. It answers which workflows fail, how often a rerun restores a passing build, and whether a targeted change improves CI.

**[Open the report in your browser](https://danr-ghub.github.io/ci-reliability-analytics/)** · **[Read the full study](https://danr-ghub.github.io/ci-reliability-analytics/study.html)** ([po polsku](https://danr-ghub.github.io/ci-reliability-analytics/pl/study.html)) · **[Download the Power BI report](https://github.com/DanR-ghub/ci-reliability-analytics/raw/main/powerbi/RerunStudy.pbix)** ([template with the latest data](powerbi/RerunStudy.pbit))

## Rerun study

How often does a rerun turn a failed CI run green, and what does it cost? I measured it in ten open-source projects, including VS Code (Microsoft), PyTorch (Meta), and Angular (Google). The Power BI report compares them and links every result to its runs on GitHub.

| 58–89% | 28 min to 3.6 h | $885 |
| --- | --- | --- |
| of rerun failures turned green in the nine projects where people start most reruns | is the typical time from a failed run to a green one, depending on the project | is the list price of one month of reruns in nine projects, not counting their own machines |

These numbers cover the runs from June 1 to November 29, 2026, and from February 9 for Angular and Netty. The cost covers November 2026, the last complete month of the data. PyTorch has no cost, because its sample ends on September 20. The reports add a new week every Monday.

<table>
<tr>
<td width="50%"><img src="docs/images/rerun-report.jpg" alt="Results page of the Power BI report: the runs, failed runs, reruns, and green reruns of ten projects, with charts of recovery, second reruns, and who started the reruns"></td>
<td width="50%"><img src="docs/images/power-bi-over-time.jpg" alt="Over time page of the Power BI report: the share of failed runs that were rerun and the estimated cost of reruns of each project by month, from June 2026"></td>
</tr>
<tr>
<td>Results in the Power BI report</td>
<td>Results by month in the Power BI report</td>
</tr>
<tr>
<td valign="top"><img src="docs/images/browser-report.jpg" alt="Results page of the browser report in the dark theme: the main findings at the top, then the results of ten projects, with VS Code highlighted in every table and chart"></td>
<td valign="top"><img src="docs/images/browser-recommendations.jpg" alt="Recommendations page of the browser report: one card for each project, with Microsoft, Meta, and Google at the top of the three columns"></td>
</tr>
<tr>
<td>Results in the <a href="https://danr-ghub.github.io/ci-reliability-analytics/">browser report</a>, with VS Code highlighted</td>
<td>What each project should do, in the browser report</td>
</tr>
</table>

- [The full study](https://danr-ghub.github.io/ci-reliability-analytics/study.html): the question, the data, the method, the results, and the errors I found in my own data, also [in Polish](https://danr-ghub.github.io/ci-reliability-analytics/pl/study.html) and as a PDF in [English](https://danr-ghub.github.io/ci-reliability-analytics/study.pdf) and [Polish](https://danr-ghub.github.io/ci-reliability-analytics/pl/study.pdf)
- [What each project should do](docs/analysis/rerun-study-results.md#what-should-each-project-do)
- [Study results](docs/analysis/rerun-study-results.md)
- [How I chose, collected, and checked the data](rerun_study/README.md)
- [Open the report in your browser](https://danr-ghub.github.io/ci-reliability-analytics/) and [how it is built](docs/browser-report.md)
- [Download the Power BI report](powerbi/RerunStudy.pbix), which also works offline, or the [template](powerbi/RerunStudy.pbit), which loads the latest data from GitHub when you open it
- [Report pages and methodology](docs/power-bi-kpi.md)

## How it is built

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/data-flow-dark.svg">
  <img src="docs/images/data-flow-light.svg" alt="Data flow: Python collects runs from the GitHub Actions REST API every week into raw JSON Lines files in git. DuckDB and dbt turn them into bronze, silver, and gold layers, exported as CSV files. The Power BI report, the browser report on GitHub Pages, and the full study read the CSV files.">
</picture>

| Part | Tools |
| --- | --- |
| Collect the data | Python, GitHub REST API |
| Store and model it | DuckDB, dbt, SQL |
| Report | Power BI: DAX, PBIP and TMDL files |
| Website and full study | JavaScript, HTML, CSS, Jinja, GitHub Pages |
| Checks | GitHub Actions, Python tests, Playwright, axe-core, lychee |

The data goes through three layers in dbt: bronze views of the raw tables, silver tables that classify runs and jobs, and gold tables for the reports. The tables the reports read are exported to CSV files in [`data/gold`](data/gold), so the Power BI report and the browser report show the same numbers and a pull request shows each changed row. [Data architecture](docs/data-architecture.md) explains the layers, where each raw file comes from, and why I chose DuckDB.

Every Monday, a workflow collects the weeks that have finished and opens a pull request with the new data ([Weekly data refresh](docs/data-refresh.md)). Every pull request rebuilds the models, the data of the Power BI report, and the website from the data in this repository. The check fails if any file changes or if a number on the website differs from the [SQL check](powerbi/validation/rerun-study.sql). A [DAX query](powerbi/validation/rerun-study.dax) checks the Power BI report against the same SQL.

### Why not Microsoft Fabric

I planned to host this pipeline in Microsoft Fabric, so I worked out the cost first. The smallest fixed capacity costs about $321 a month if it runs all the time, while one build of all the dbt models takes 8 seconds. I kept the bronze, silver, and gold layers, which are also the usual design of a Fabric lakehouse, and run everything for $0: GitHub Actions collects the data every week, DuckDB and dbt build the layers, and the Power BI template loads the latest data when it is opened. [What I compared and what it costs](docs/fabric-cost.md) has the details.

## Pilot

The pilot uses selected public workflows from Microsoft TypeScript, Google Guava, and Docker Compose. The first metric is the share of initially failed runs that succeed on a later attempt. The selected cases validate the calculation.

- [Pilot findings](docs/pilot/workflow-linkage.md)
- [Run the pilot locally](docs/local-pipeline.md)
- [Collect runs from GitHub](docs/resumable-ingestion.md)
- [Go build cache experiment](docs/experiments/typescript-go-build-cache-results.md)
- [Product roadmap](docs/roadmap.md)

## Project use

You can read the published findings and use any demo made available through its public interface. Reuse of original project materials requires prior written permission as described in the [rights notice](LICENSE). Contact the [project owner](https://github.com/DanR-ghub) to request permission or discuss a collaboration.
