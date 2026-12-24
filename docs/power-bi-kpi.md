# Power BI report

The report answers three questions about ten open-source projects: how often does a rerun turn a failed pull request run green, what do the reruns cost, and what should each project do?

## Open the report

| File | Use it to | Data |
| --- | --- | --- |
| [RerunStudy.pbit](../powerbi/RerunStudy.pbit), a template | See the latest results | Holds no data. Loads the CSV files from GitHub each time you open it, so it shows the last weekly refresh I merged. |
| [RerunStudy.pbix](../powerbi/RerunStudy.pbix) | View the report offline | Keeps a copy of the data, refreshed with each release. |
| [RerunStudy.pbip](../powerbi/RerunStudy.pbip) with the folders next to it | Edit the report | Text files with no data. Select **Refresh now** after you open it. |

All three need Power BI Desktop. The [browser report](browser-report.md) shows the main results without it.

When you open the template, keep the address in `DataFolder` and select **Load**. The first time, Power BI may ask how to sign in to GitHub: choose **Anonymous**, because the files are public.

## Pages

| Page | What it shows |
| --- | --- |
| Results | How many failed runs were rerun and turned green in each project. Whether a second rerun helps, and who started the reruns. |
| Cost of reruns | The estimated cost of reruns, and the jobs that start again most often. |
| Over time | Two charts from the month in which every project has data: one line per project of the rerun rate, the recovery, or the cost per green run by month, and the estimated cost of reruns in each complete month. On the cost chart, a dot at $0 is a month I counted whose reruns had no GitHub price, such as PyTorch in June 2026, when all of them ran on its own machines. The tooltip gives the exact cost and the hours on own machines. Below them, a table of every complete month and notes on the changes in the projects' CI. The slicer next to the project picks the measure of the first chart. [Results over time](analysis/trends-over-time.md) explains the months and the notes. |
| Random failures | How often job failures pass on the same commit in each project, why jobs failed at random in the last four weeks, read from their logs, and the jobs and tests that fail at random most often. A test is listed after 5 runs of 3 pull requests, with the day of its last failure, because the recommendations name a test only if it also failed in the last week of the data. The causes and tests do not follow the date filter, and PyTorch has no causes, because GitHub had deleted its logs. |
| Recommendations | One card per project with its recommendations in the order to do them, each in bold with the reason under it, and a link to the [page with its numbers](analysis/recommendations). A card scrolls if a refresh gives it more recommendations than fit. |
| Run evidence | Every failed run that was rerun, with the original failure, its reruns, its jobs, and a link to GitHub. |

## How the numbers are calculated

| Measure | Definition |
| --- | --- |
| Failed runs | Runs whose first attempt ended with `failure`, without the [runs that never started a job](analysis/rerun-study-results.md#a-quarter-of-the-failed-runs-never-started) and the [runs that a job stopped on purpose](analysis/rerun-study-results.md#pytorch-runs-that-asked-for-no-ci). |
| Rerun rate | Share of failed runs that were rerun. |
| Recovery | Share of rerun failures in which a later attempt succeeded. |
| Time to green | Median time from the end of the failed run to the end of the first successful rerun. It is an estimate, because GitHub does not publish when an attempt ended. |
| 95% interval | Wilson interval for recovery. It is wide for small samples, and wider in projects whose weeks differ a lot, because runs of the same week often fail together ([how I calculate it](analysis/rerun-study-protocol.md#how-certain-the-rates-are)). The column `recovery_times_fewer_runs` of `report_projects` says how much wider. It covers all the weeks of a project, so a date filter does not change it. |
| Estimated cost | Covers the last complete month of the data, the same calendar month for every project, so the costs can be compared. A box to the right of the numbers on the Cost page names the month, and moves on by itself when the next month is complete. PyTorch has no costs, because its data ends earlier. Job time in reruns of failed runs, rounded up to full minutes per job, at [GitHub list prices](https://docs.github.com/en/billing/reference/actions-runner-pricing) from December 3, 2026. The projects may pay less or nothing. |
| Per green run | Estimated cost of all reruns, divided by the failed runs that turned green. It is too low for a project that also uses its own machines, such as VS Code and Airflow. I added it after seeing the results. |
| Own hours | Job time on machines without a GitHub list price. It is not part of the cost. 0 means a project ran no rerun jobs on its own machines, and an empty cell means it has no data for the month. |
| Share of partial reruns | How often a job started again in reruns that kept other jobs from the previous attempt. |
| Jobs that fail at random | Jobs that failed and then passed in a rerun of the same commit. The share is among the failures that ran again. |

Most projects start on June 1, 2026. Angular and Netty start on February 9, because they rerun fewer runs. Every project except PyTorch gets a new week every Monday ([Weekly data refresh](data-refresh.md)), and the subtitle of the Results page shows the last day of the data. PyTorch is a random sample of 16,186 of its 51,636 runs from June 1 to September 20, so its counts, hours, and cost are about a third of the full numbers. The notes on the Results and Random failures pages say when the projects start.

The report hides groups that are too small to compare:

- Second reruns: projects with fewer than 25 of them, or where bots start at least half of the reruns.
- People and bots: projects with fewer than 10 runs in either group. A line under the chart says how many runs bots reran in the other projects.
- Repeated jobs: projects with fewer than 100 partial reruns, and jobs with a median under one minute.
- Jobs that fail at random: jobs with a median under one minute.

The [study protocol](analysis/rerun-study-protocol.md) has the full rules, and the [results](analysis/rerun-study-results.md) discuss what the numbers mean.

## Check the numbers

[rerun-study.sql](../powerbi/validation/rerun-study.sql) calculates every project's numbers in DuckDB. [rerun-study.dax](../powerbi/validation/rerun-study.dax) reads the same numbers from the report in DAX query view. The two results must match. The queries count weeks and months in UTC, so they give the same numbers in every time zone. [rerun-trend.sql](../powerbi/validation/rerun-trend.sql) and [rerun-trend.dax](../powerbi/validation/rerun-trend.dax) do the same for every project and month of the Over time page, and [rerun-causes.sql](../powerbi/validation/rerun-causes.sql) and [rerun-causes.dax](../powerbi/validation/rerun-causes.dax) for the causes and tests of the random failures.

## Rebuild the data

Run these commands from the repository root. The [local pipeline guide](local-pipeline.md) explains how to install the dependencies.

```console
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
python scripts/export_report_data.py data/local/rerun-study.duckdb
python scripts/write_project_pages.py data/local/rerun-study.duckdb
python scripts/write_site.py data/local/rerun-study.duckdb
```

Then refresh the report in Power BI Desktop and save the PBIX again. After a change to the report or its model, also export the template again from the PBIP with **File → Export → Power BI template**. New data alone does not change the template. Pull requests that change the data, the models, or the report repeat these commands. They fail if the report tables, the project pages, or the browser report differ from the files in the pull request.

## Where the data comes from

The report reads the CSV files in [`data/gold`](../data/gold), the same files as the browser report. [Data architecture](data-architecture.md#report-tables) explains how they are made.

Each table of the report has one Power Query query with the same steps:

| Step | What it does |
| --- | --- |
| `Source` | Reads the file with `ReadReportTable`, a function that every query shares. It reads the file from the folder in `DataFolder` and turns empty fields into missing values. |
| `Columns` | Keeps the columns the report uses. |
| `Typed` | Sets the type of each column. It reads numbers and dates in the `en-US` format, so a computer with other regional settings, such as a comma for decimals, reads them the same way. |
| `UTC` | Only in Runs and Reruns. The files give times in UTC, such as `2026-11-23T14:05:00Z`. The step keeps the time and drops the zone, because Power BI would otherwise convert it to the time zone of the computer. |
| `Renamed` | Gives the columns the names the report shows. |

A refresh replaces each table with the rows in its file. More rows, such as those of a new collection, need no new query.

### Point the report at another folder

`DataFolder` is a parameter. Its default value, which the template also suggests, is the address of `data/gold` on the `main` branch on GitHub:

```text
https://raw.githubusercontent.com/DanR-ghub/ci-reliability-analytics/main/data/gold/
```

To read your own copy, for example after rebuilding the data, open **Transform data**, select **Edit parameters**, and enter the folder, such as `C:\data\ci-reliability-analytics\data\gold\`. The value must end with `/` or `\`. A value that starts with `http` is read from the web, and any other value as a folder on this computer. Power BI asks once how to sign in to a new source: choose **Anonymous** for GitHub.

I keep the GitHub address in the saved files, because a local folder would put the path of my computer into a public file.
