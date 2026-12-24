# Results over time

The weekly refresh adds a week to each project every Monday, so the reports can show whether reruns help more or less over time. The Over time page of the [browser report](../browser-report.md) and of the [Power BI report](../power-bi-kpi.md) shows the rerun rate, the recovery, and the cost per green run of each project by month, and a second chart of the estimated cost of reruns in each complete month. Both reports show only the complete months. The charts start in June 2026, the month in which every project has data, and the table also lists the complete months before it.

## Months, not weeks

A week has too few runs. Angular and Netty rerun a median of 4 to 5 failed runs a week, and every one of their weeks so far has fewer than 25. A month has about four times as many, and the large projects have several hundred.

A week runs from Monday to Sunday in UTC and belongs to the month of its Thursday, which holds most of its days, as the weeks of ISO 8601 do. So no week is split between two months. Until December 7, 2026, a week belonged to the month of its Monday. I changed it so that a month is complete as soon as its last week has been collected: November 2026 ends on Sunday, November 29, and not with the week to December 6 ([protocol](rerun-study-protocol.md#cost-repeated-jobs-and-second-reruns)). The model [`report_months`](../../dbt/models/marts/report/report_months.sql) counts the weeks that the data covers in each month and gives each month a status:

| Status | Meaning |
| --- | --- |
| Complete | The data covers every week of the month. |
| In progress | The newest data ends inside the month, so the next weeks add to it. |
| Partial | The data of the project starts or ends inside the month, so it will never be complete. February has three weeks for Angular and Netty, because their data starts on February 9, and September has three of four for PyTorch, because its sample ends on September 20. |

Both reports show only the complete months. Until December 17, 2026, they also showed the other months, the browser report as an open circle with a dashed line. But a month with fewer weeks has fewer runs and a lower cost, so it invited comparisons with months that are not alike. The newest month now appears on the Monday after its last week has been collected.

## Months with too few runs

A share or an average needs at least 25 runs behind it, the same rule as for the 95% intervals in the rest of the report: 25 failed runs for the rerun rate, 25 rerun failures for the recovery, and 25 runs that turned green for the cost per green run. A month with fewer has no interval and is gray in the tables. The browser report keeps it in the chart as a small open dot that no line reaches, because hiding it would hide every month of recovery for Angular.

In the browser report, the scale of the cost fits the months with enough runs, so that one month with 15 green runs cannot squeeze the others. A month with too few runs above the scale shows as a triangle at the top.

## One chart for all projects

Both reports draw all projects on one chart, so they can be compared on one scale. Each project has a color close to the one in its logo: blue for VS Code, red for Angular, orange for PyTorch, yellow for CPython, green for Airflow, black for Next.js, dark blue for Moby, and pink for Trino. Netty and containerd have no strong color of their own, so they are purple and gray. Ten lines are more than colors can tell apart reliably, especially for readers with color vision deficiency, so the legend, the tooltip, the project filter, the highlight, and the table below give the same information. In the dark theme of the browser report, Next.js, Moby, and containerd get lighter versions of their colors, because black, dark blue, and dark gray would not show on the dark background.

In the browser report, a click on a project in the legend highlights its line, and the tooltip of a month lists every project, the highest value first, with the runs behind it. The table of months shows about ten rows and scrolls the rest under its header, as in Power BI.

Power BI cannot mark single months on a line, so its chart leaves a gap in the line for a month with fewer than 25 runs. The table below the chart lists every complete month, with the small ones in gray. The scale starts at zero and ends one step above the highest month: at most 100% for a share, and rounded to 50 cents for the cost.

## Notes on larger changes

I looked for the months in which a result seems to change more than chance explains: two months in a row, each with at least 25 runs, whose 95% intervals do not overlap. With the runs up to November 22, eight projects had 21 such pairs of months, for the rerun rate or the recovery. Ten projects, two measures, and up to nine pairs of months make many comparisons, so some of these changes are chance. The intervals that I used here also treated the runs of a week as independent, so they were [too narrow](rerun-study-protocol.md#how-certain-the-rates-are).

On December 23, 2026, I looked again with the runs up to December 13. November is now complete, and I left out December, which is still in progress. The same eight projects have 22 such pairs. The new one is the rerun rate of Netty, which rose again in November.

**Only one of the 22 changes is confirmed.** On the same day, I [adjusted them for many comparisons](rerun-study-protocol.md#many-comparisons) and for runs of the same week that fail together. Only the fall of the rerun rate in Angular from February to March still holds. Each of the others can be chance, even where a change in the project's CI fits it. That does not mean that nothing changed, because the method misses many real changes between two months. I keep the notes, because they describe what the projects did, and mark the changes as possibly chance.

| Project | Share | Months | From | To | p-value | Adjusted p-value | Confirmed |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| Angular | Rerun rate | February to March | 16% (48 of 299) | 4% (12 of 315) | under 0.001 | 0.012 | yes |
| Trino | Recovery | June to July | 94% (131 of 140) | 79% (99 of 126) | 0.002 | 0.077 | no |
| Netty | Rerun rate | September to October | 19% (35 of 180) | 6% (20 of 342) | 0.003 | 0.191 | no |
| Trino | Recovery | October to November | 82% (73 of 89) | 97% (68 of 70) | 0.007 | 0.284 | no |
| Netty | Recovery | February to March | 46% (21 of 46) | 76% (38 of 50) | 0.016 | 0.620 | no |
| CPython | Rerun rate | August to September | 30% (139 of 462) | 21% (95 of 449) | 0.021 | 1.000 | no |
| Trino | Rerun rate | July to August | 26% (126 of 493) | 18% (122 of 662) | 0.025 | 1.000 | no |
| Next.js | Rerun rate | August to September | 29% (443 of 1,521) | 21% (417 of 1,975) | 0.029 | 1.000 | no |
| Netty | Rerun rate | October to November | 6% (20 of 342) | 14% (25 of 174) | 0.041 | 1.000 | no |
| Netty | Rerun rate | March to April | 30% (50 of 165) | 15% (23 of 152) | 0.043 | 1.000 | no |
| Airflow | Rerun rate | October to November | 13% (237 of 1,821) | 26% (133 of 507) | 0.079 | 1.000 | no |
| Next.js | Rerun rate | September to October | 21% (417 of 1,975) | 27% (400 of 1,487) | 0.103 | 1.000 | no |
| PyTorch | Recovery | June to July | 22% (28 of 125) | 42% (76 of 181) | 0.108 | 1.000 | no |
| PyTorch | Recovery | August to September | 23% (18 of 78) | 53% (24 of 45) | 0.122 | 1.000 | no |
| VS Code | Rerun rate | June to July | 39% (401 of 1,029) | 28% (288 of 1,012) | 0.152 | 1.000 | no |
| VS Code | Rerun rate | August to September | 30% (356 of 1,174) | 39% (619 of 1,572) | 0.161 | 1.000 | no |
| PyTorch | Recovery | July to August | 42% (76 of 181) | 23% (18 of 78) | 0.181 | 1.000 | no |
| PyTorch | Rerun rate | July to August | 25% (181 of 726) | 17% (78 of 467) | 0.217 | 1.000 | no |
| VS Code | Rerun rate | October to November | 38% (803 of 2,118) | 30% (293 of 967) | 0.238 | 1.000 | no |
| PyTorch | Rerun rate | June to July | 18% (125 of 695) | 25% (181 of 726) | 0.241 | 1.000 | no |
| PyTorch | Rerun rate | August to September | 17% (78 of 467) | 10% (45 of 439) | 0.294 | 1.000 | no |
| Airflow | Rerun rate | September to October | 9% (99 of 1,089) | 13% (237 of 1,821) | 0.419 | 1.000 | no |

The rule that puts a week in a month matters too. With the Monday rule that I used until December 7, the changes in Moby and the rise in Angular from March to April passed the test, and the changes in CPython, in Trino from July to August and from October to November, in Netty from March to April, and in the PyTorch rerun rate from August to September did not. Moving one week to the next month is enough to cross the line, which is one more sign that a single change between two months can be chance. The table above uses the Thursday rule.

For each change, I read the history of the project's workflow file through the GitHub API, the jobs that failed in the reruns, and the machines the jobs ran on. The seed [`trend_notes.csv`](../../dbt/seeds/trend_notes.csv) keeps a note for each change that I could tie to a change in the project's CI, or that needs a warning, with a link to the pull request or commit. The reports show it on the chart and below it.

| Project | Change | What I checked |
| --- | --- | --- |
| PyTorch | Recovery rose from 22% in June to 42% in July. In June, 76 of the 125 rerun failures had failed in the aarch64 jobs or the docs build, and 2 of them turned green. Of the other 49, 26 did, about the same share as the other failures in July, 71 of 143. | The project moved the docs build to a workflow of its own on June 1, and built aarch64 with GCC 15 from June 16 until it reverted the change on June 29 ([commit](https://github.com/pytorch/pytorch/commit/d8407653cb83447ecee64ce609a1b1bc18c5fb60)). The data does not show that these changes caused the failures. |
| PyTorch | Recovery rose from 23% in August to 53% in September. In August, 36 of the 78 rerun failures had failed in the CUDA 13 builds with clang20, and 2 of them turned green. In September, 4 of 45 had. | Most of these failures came in the week of August 24, when the project added a GPU architecture to the builds ([#194685](https://github.com/pytorch/pytorch/pull/194685)). The data does not show that the change caused them, and September has few reruns. |
| Airflow | From October 25, runs of maintainers use Airflow's own AWS machines through RunsOn ([#74889](https://github.com/apache/airflow/pull/74889)). RunsOn reruns a job by itself when AWS takes back a Spot machine. | Rerun hours on machines without a GitHub price rose from 9 to 273 in the week of October 26. Bots started 58 of the 102 reruns that week, against 4 a week before. The share of failed runs that were rerun rose from 9% in September to 13% in October and 26% in November. |
| VS Code | From October 16, pull request checks skip the jobs and tests that a change cannot affect ([#342091](https://github.com/microsoft/vscode/pull/342091)). | The share of failed runs that were rerun fell from 46% in the three weeks before October 19 to 25% in the five weeks after, and by month from 38% in October to 30% in November. |
| VS Code | On November 6, pull request checks stopped running the macOS jobs ([#346383](https://github.com/microsoft/vscode/pull/346383)), after the Windows and Linux jobs had moved to 8-core machines. | Rerun hours on `macos-26-xlarge`, the most expensive machine, fell from 14 to 18 a week in mid-October to none from November 2. |
| Netty | The share of failed runs that were rerun fell from 19% in September to 6% in October, and rose to 14% in November. Netty started to cache its Docker build images on September 18 ([#17530](https://github.com/netty/netty/pull/17530)) and to build only the modules a change affects on October 2 ([#17736](https://github.com/netty/netty/pull/17736)). | The data does not show which change mattered, or why the share rose again. |
| Angular | The share of failed runs that were rerun fell from 18% in the first two weeks to 4% in March. | The workflow file changed in these weeks only to update shared actions and dependencies. The data has no jobs of first attempts from then, so I found no cause, and the note says so. |

The other changes have no note:

| Project | Change |
| --- | --- |
| VS Code | The rerun rate fell from 39% in June to 28% in July, and rose from 30% in August to 39% in September. |
| PyTorch | The rerun rate rose from 18% in June to 25% in July, and fell to 17% in August and 10% in September. The recovery fell from 42% in July to 23% in August. |
| Trino | Recovery fell from 94% in June to 79% in July, and rose from 82% in October to 97% in November. The rerun rate fell from 26% in July to 18% in August. |
| Next.js | The rerun rate fell from 29% in August to 21% in September, and rose to 27% in October. |
| CPython | The rerun rate fell from 30% in August to 21% in September. |
| Netty | Recovery rose from 46% in February to 76% in March, and the rerun rate fell from 30% in March to 15% in April. |

For the changes in VS Code, PyTorch from June to August, Trino from June to July, and Next.js, the workflow history shows no single change that could explain them. Most of them go back to the level of the month before. I have not yet read the workflow history for the changes that the Thursday rule added: CPython, Trino from July to August and from October to November, Netty from March to April, and the PyTorch rerun rate in September. The Netty recovery change was already in the data before the runs from June 1, and its February failures that did not turn green came from many different jobs, so I did not look further.

## What the notes mean for the results

The first PyTorch note was not a change in its CI. It was a mistake in my data: from September 15, a job stops CI on purpose when a pull request asks for no CI, and I had counted these runs as failed. The study now leaves them out, and [PyTorch runs that asked for no CI](rerun-study-results.md#pytorch-runs-that-asked-for-no-ci) shows the results before and after.

The Airflow change affects the cost: from October 25, many of its jobs run on machines without a GitHub price, so its cost per green run is too low from then on.

## Check the numbers

[rerun-trend.sql](../../powerbi/validation/rerun-trend.sql) calculates every number of the trend from the analytics tables in DuckDB, without `report_months`. [`write_site.py`](../../scripts/write_site.py) stops if the browser report shows a different number, and [rerun-trend.dax](../../powerbi/validation/rerun-trend.dax) reads the same numbers from the Power BI report. The dbt test [`months_add_up_to_projects`](../../dbt/tests/months_add_up_to_projects.sql) checks that the months of each project add up to the whole project.

The notes are written by hand, so their numbers can fall behind the data. Some of them did: after the rule for the weeks changed on December 7 and new weeks arrived, the notes still had the old numbers. I corrected them on December 23, 2026. Since then, the dbt test [`trend_notes_match_the_data`](../../dbt/tests/trend_notes_match_the_data.sql) calculates the numbers of each note again and fails if one of them differs. If a note names a change between two months that is not confirmed, the test also fails if the note does not say that it can be chance.
