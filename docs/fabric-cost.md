# Why the pipeline does not run in Microsoft Fabric

I planned to host this pipeline in Microsoft Fabric. Before building anything, I checked what it would cost and what else could do the job. I read the prices and the documentation on December 15, 2026.

## Decision

I did not deploy it to Fabric. Everything runs for $0 without it:

| Part | In Fabric | What I use |
| --- | --- | --- |
| Collect the data every week | Scheduled notebook or pipeline | [GitHub Actions](data-refresh.md) |
| Bronze, silver, and gold layers | Lakehouse or warehouse | [DuckDB and dbt](data-architecture.md), built again on every pull request |
| Share the Power BI report | Workspace and a scheduled refresh | A [template](power-bi-kpi.md#open-the-report) that loads the latest data when it is opened |
| Share the results without Power BI | Publish to web | [Browser report](browser-report.md) on GitHub Pages |

The bronze, silver, and gold layers are also the [design Microsoft recommends for a Fabric lakehouse](https://learn.microsoft.com/en-us/fabric/onelake/onelake-medallion-lakehouse-architecture), so the structure of the data would not change if I moved it there.

I would look at Fabric again if the data no longer fit in git and on one machine, or if a team needed the report in a shared workspace with access control.

## What the pipeline needs

These are the times of the [weekly refresh of December 14, 2026](https://github.com/DanR-ghub/ci-reliability-analytics/actions/runs/49414356330). It took 83 minutes.

| Step | Time |
| --- | ---: |
| Collect runs, attempts, and jobs from the GitHub API | 81 min |
| One dbt build: 47 models, 3 seeds, and 202 tests | 8 s |

[GitHub Actions is free for public repositories](https://docs.github.com/en/billing/concepts/product-billing/github-actions). The raw files take 18 MB, the CSV files 16 MB, and the database 106 MB. Compute and storage are therefore not what makes a hosted version expensive. A capacity that runs all month and the licenses are.

## What Fabric costs

Prices are for the Poland Central region, without tax, from the [Azure price list](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices). One capacity unit (CU) costs $0.22 per hour. I worked out the monthly prices from that rate.

| Option | Price per month | What to know |
| --- | ---: | --- |
| [Trial](https://learn.microsoft.com/en-us/fabric/fundamentals/fabric-trial) | $0 | Lasts 60 days, with 4 or 64 CU. A new organization may get only 4. The content is kept for 14 more days. |
| F2, the smallest fixed capacity, always on | $321 | 2 CU × $0.22 × 730 hours. |
| F2, one hour a week | about $2 | I would have to [pause and resume it](https://learn.microsoft.com/en-us/fabric/enterprise/pause-resume) automatically. Pausing also bills the usage that Fabric had spread over later hours. |
| [F0, pay per use](https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing) | see below | Nothing is paid while nothing runs. F0 is in preview, and some work costs up to three times the normal rate. |
| Storage | under $0.05 | $0.024 per GB, for less than 2 GB. |
| [Power BI Pro](https://www.microsoft.com/en-us/power-platform/products/power-bi/pricing) | $14 per person | Billed yearly. Below 64 CU, [everyone who opens the report needs it](https://learn.microsoft.com/en-us/fabric/enterprise/licenses), unless the report is [published to the web](https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-publish-to-web) for everyone. |

### The weekly refresh on F0

These are estimates. The documentation of the Python notebook does not say how many CU it uses, so I assume 1 CU.

| Part | Price per month | How I estimated it |
| --- | ---: | --- |
| Collection | about $1.30 | 81 minutes a week on 1 CU. In GitHub Actions it costs $0. |
| dbt build | about $0.20 | 10 minutes a week on 1 CU, to include the start of the notebook. |
| Refresh of the report | not estimated | I would have to measure it. Power BI costs $0.66 per CU hour on F0, three times the normal rate. |

So the compute is cheap if it is paused or billed by use. The cost comes from a capacity that runs all the time and from the licenses.

## What else counted

- **The account.** Power BI and Fabric do not accept a personal email address. Microsoft describes [a way through a Microsoft 365 trial](https://learn.microsoft.com/en-us/power-bi/fundamentals/service-self-service-signup-for-power-bi), which needs a credit card and has to be canceled within 30 days to stay free. The Fabric trial ends after 60 days, so a report hosted there would stop working.
- **The SQL.** The [dbt job in Fabric](https://learn.microsoft.com/en-us/fabric/data-factory/dbt-job-overview) has no DuckDB adapter. The models use DuckDB syntax such as `group by all`, `filter`, and `qualify`. Rewriting them in T-SQL would leave me with two versions of the same logic.
- **A way around it.** The [Python notebook in Fabric](https://learn.microsoft.com/en-us/fabric/data-engineering/using-python-experience-on-notebook) comes with DuckDB, can install packages, and can run on a schedule, so it could probably run the models as they are. I have not tested it.

## Other options

| Option | Price per month | Why I did not choose it |
| --- | ---: | --- |
| Power BI Pro alone | $14 | The simplest way to refresh the report on a schedule, because it already reads the CSV files from GitHub. The browser report already shows the main results online for free. |
| [MotherDuck](https://motherduck.com/docs/about-motherduck/billing/pricing/), free plan | $0 | The closest to the local build, because it is hosted DuckDB. But the Power BI service [needs a gateway on a Windows computer](https://motherduck.com/docs/integrations/bi-tools/powerbi/powerbi-service) to refresh from it. |
| [Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) | $0 | The models would need another SQL dialect, and access to the internet is limited to some domains. |
