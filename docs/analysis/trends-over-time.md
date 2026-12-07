# Results over time

The weekly refresh adds a week to each project every Monday, so the reports can show whether reruns help more or less over time. The Over time page of the [browser report](../browser-report.md) and of the [Power BI report](../power-bi-kpi.md) shows the rerun rate, the recovery, and the cost per green run of each project by month.

## Months, not weeks

A week has too few runs. Angular and Netty rerun a median of 4 to 5 failed runs a week, and every one of their 41 weeks has fewer than 25. A month has about four times as many, and the large projects have several hundred.

A week runs from Monday to Sunday in UTC and belongs to the month of its Monday, so no week is split between two months. The model [`report_months`](../../dbt/models/marts/report/report_months.sql) counts the weeks that the data covers in each month and gives each month a status:

| Status | Meaning | In the browser report |
| --- | --- | --- |
| Complete | The data covers every week of the month. | A filled dot |
| In progress | The newest data ends inside the month, so the next weeks add to it. | An open circle and a dashed line |
| Partial | The data of the project starts or ends inside the month, so it will never be complete. September has one week for most projects, because their data starts on September 28. | The same as In progress |

The table of months in both reports shows how many weeks each month covers, such as `3 of 5 so far`.

## Months with too few runs

A share or an average needs at least 25 runs behind it, the same rule as for the 95% intervals in the rest of the report: 25 failed runs for the rerun rate, 25 rerun failures for the recovery, and 25 runs that turned green for the cost per green run. A month with fewer has no interval and is gray in the tables. The browser report keeps it in the chart as a small open dot that no line reaches, because hiding it would hide 8 of the 10 months of recovery for Angular.

In the browser report, the scale of the cost fits the months with enough runs, so that one month with 15 green runs cannot squeeze the others. A month with too few runs above the scale shows as a triangle at the top.

## One chart for all projects

Both reports draw all projects on one chart, so they can be compared on one scale. Each project has a color close to the one in its logo: blue for VS Code, red for Angular, orange for PyTorch, yellow for CPython, green for Airflow, black for Next.js, dark blue for Moby, and pink for Trino. Netty and containerd have no strong color of their own, so they are purple and gray. Ten lines are more than colors can tell apart reliably, especially for readers with color vision deficiency, so the legend, the tooltip, the project filter, the highlight, and the table below give the same information. In the dark theme of the browser report, Next.js, Moby, and containerd get lighter versions of their colors, because black, dark blue, and dark gray would not show on the dark background.

In the browser report, a click on a project in the legend highlights its line, and the tooltip of a month lists every project, the highest value first, with the runs behind it. The table of months shows about ten rows and scrolls the rest under its header, as in Power BI.

Power BI cannot mark single months on a line, so its chart leaves a gap in the line for a month with fewer than 25 runs and does not mark the months that are not complete. The table below the chart lists every month, with the small ones in gray. The scale starts at zero and ends one step above the highest month: at most 100% for a share, and rounded to 50 cents for the cost.

## Notes on larger changes

I looked for the months in which a result changes more than chance explains: two months in a row, each with at least 25 runs, whose 95% intervals do not overlap. Five projects had one. For each, I read the history of the project's workflow file through the GitHub API, the jobs that failed in the reruns, and the machines the jobs ran on. The seed [`trend_notes.csv`](../../dbt/seeds/trend_notes.csv) keeps one note per change, with a link to the pull request or commit, and the reports show it on the chart and below it.

| Project | Change | What I checked |
| --- | --- | --- |
| PyTorch | Recovery rose from 27% in August to 55% in September. In August, 38 of the 92 rerun failures had failed in the CUDA 13 builds with clang20, and 3 of them turned green. In September, 2 of 31 had. | Most of these failures came in the week of August 24, when the project added a GPU architecture to the builds ([#194685](https://github.com/pytorch/pytorch/pull/194685)). The data does not show that the change caused them, and September has few reruns. |
| Airflow | From October 25, runs of maintainers use Airflow's own AWS machines through RunsOn ([#74889](https://github.com/apache/airflow/pull/74889)). RunsOn reruns a job by itself when AWS takes back a Spot machine. | Rerun hours on machines without a GitHub price rose from 9 to 273 in the week of October 26. Bots started 58 of the 102 reruns that week, against 4 a week before. |
| VS Code | From October 16, pull request checks skip the jobs and tests that a change cannot affect ([#342091](https://github.com/microsoft/vscode/pull/342091)). | The share of failed runs that were rerun fell from 46% in the three weeks before October 19 to 25% in the five weeks after. |
| VS Code | On November 6, pull request checks stopped running the macOS jobs ([#346383](https://github.com/microsoft/vscode/pull/346383)), after the Windows and Linux jobs had moved to 8-core machines. | Rerun hours on `macos-26-xlarge`, the most expensive machine, fell from 14 to 18 a week in mid-October to none from November 2. |
| Netty | Fewer failed runs were rerun after September 18. Netty started to cache its Docker build images that day ([#17530](https://github.com/netty/netty/pull/17530)) and to build only the modules a change affects on October 2 ([#17736](https://github.com/netty/netty/pull/17736)). | The data does not show which change mattered. |
| Angular | The share of failed runs that were rerun fell from 18% in the first two weeks to 3% in March. | The workflow file changed in these weeks only to update shared actions and dependencies. The data has no jobs of first attempts from then, so I found no cause, and the note says so. |

## What the notes mean for the results

The first PyTorch note was not a change in its CI. It was a mistake in my data: from September 15, a job stops CI on purpose when a pull request asks for no CI, and I had counted these runs as failed. The study now leaves them out, and [PyTorch runs that asked for no CI](rerun-study-results.md#pytorch-runs-that-asked-for-no-ci) shows the results before and after.

The Airflow change affects the cost: from October 25, many of its jobs run on machines without a GitHub price, so its cost per green run is too low from then on.

## Check the numbers

[rerun-trend.sql](../../powerbi/validation/rerun-trend.sql) calculates every number of the trend from the analytics tables in DuckDB, without `report_months`. [`write_site.py`](../../scripts/write_site.py) stops if the browser report shows a different number, and [rerun-trend.dax](../../powerbi/validation/rerun-trend.dax) reads the same numbers from the Power BI report. The dbt test [`months_add_up_to_projects`](../../dbt/tests/months_add_up_to_projects.sql) checks that the months of each project add up to the whole project.
