# Data architecture

This page explains how the data gets from GitHub to the reports, why it is split into layers, and why I chose the tools I did.

```text
GitHub REST and GraphQL APIs
        │  Python collectors in rerun_study/
        ▼
Raw files in git: data/raw/**/*.jsonl.gz, data/manifest.csv
        │  scripts/run_rerun_kpis.py checks each SHA-256 digest, DuckDB reads the files
        ▼
DuckDB  rerun_input  ──►  staging  ──►  intermediate  ──►  analytics  ──►  report
        raw tables        bronze        silver             gold            gold, shaped for the reports
                                                                              │  scripts/export_report_data.py
                                                                              ▼
                                                    data/gold/*.csv in git
                                                              │
                                    Power BI report, browser report  ◄────────┘
```

The project pages and the analysis documents read the `analytics` tables directly.

## Which script does what

Every Monday, [`scripts/refresh_data.py`](../scripts/refresh_data.py) runs the steps below in order. Every pull request rebuilds steps 3 to 5, except the PDF and the Power BI file, and fails if any file changes.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/code-map-dark.svg">
  <img src="images/code-map-light.svg" alt="Map of the code in five steps. 1, collect: capture_data.py, capture_unstarted_runs.py, capture_recovery_times.py, and capture_failed_jobs.py in rerun_study, which share github_actions_api.py, ingest_github.py, and raw_files.py. 2, record: write_manifest.py records the SHA-256 digest of each file in data/raw. 3, build: run_rerun_kpis.py checks the digests and runs dbt, which builds the bronze, silver, and gold layers in DuckDB. 4, export: export_report_data.py writes data/gold. 5, publish: the Power BI report reads data/gold and is refreshed by hand, write_site.py writes the browser report and calls write_study.py for the full study, print_study.mjs prints its PDF when the site is published, and write_project_pages.py reads the analytics tables and writes a page for each project.">
</picture>

One script of the weekly refresh is not on the map: after the jobs that failed at random are known, [`capture_failure_causes.py`](../rerun_study/capture_failure_causes.py) reads their logs ([Weekly data refresh](data-refresh.md)). The other scripts in `rerun_study/` that are not on the map read the database once, outside the weekly refresh. They choose the projects, count the weeks, check the data, compare periods, and test the prediction model. The pilot and the TypeScript experiment have their own pages: [local pipeline](local-pipeline.md) and [cache experiment](experiments/typescript-go-build-cache-results.md).

## Layers

| Layer | dbt folder | Schema | Stored as | What it does |
| --- | --- | --- | --- | --- |
| Raw | none, loaded by Python | `rerun_input` | tables | The data as collected. Python only checks and loads it. |
| Bronze | `dbt/models/staging` | `staging` | views | One view per raw table. It selects and names the columns, with no logic. |
| Silver | `dbt/models/intermediate` | `intermediate` | tables | Joins runs, attempts, and jobs to the window they were collected in and classifies them. For example, it decides which runs are eligible and which jobs were kept from an earlier attempt. |
| Gold | `dbt/models/marts/rerun` | `analytics` | tables | The results of the study: rates, costs, recommendations. |
| Gold | `dbt/models/marts/report` | `report` | tables | The same results, one table per table of the reports, with readable values. They are exported as CSV files. |

Each layer reads only from layers below it or from its own layer:

- Only bronze reads the raw tables. Silver and gold never use `source()`.
- Silver reads bronze and other silver models.
- Gold reads silver, bronze, and other gold tables. Some gold tables take job names straight from bronze, because there is nothing to classify.

The tests in `dbt/tests` are the one exception. They recalculate gold numbers with SQL written directly against the raw tables, so they do not share the logic they check.

Bronze views take no space and always show the raw table as it is. Silver models are tables, because several gold tables read each of them. The views do not name the database, so a renamed copy of the database file still works ([`portable_relations.sql`](../dbt/macros/portable_relations.sql)).

### Names

| Layer | Pattern | Example |
| --- | --- | --- |
| Bronze | `stg_<source>__<table>` | `stg_rerun__attempts` |
| Silver | `int_rerun_<what>` | `int_rerun_qualifying_attempts` |
| Gold | the names the reports already use | `rerun_workflow_kpis` |
| Report tables | `report_<what>`, the name of the CSV file | `report_failed_runs` |

The gold names did not change. The Power BI model, the website, the project pages, and the analysis documents read them, and new names would break them for no gain. I did not add `fct_` and `dim_` prefixes either: the gold tables are tables for reports, not a star schema. The Power BI model defines its own relationships.

## Raw files

### What I collect

All collectors are in [rerun_study](../rerun_study/README.md). They resume after an interruption, wait out the rate limit, and retry temporary server errors.

Each collection of one workflow gets its own folder, named after the repository and the window of runs it covers. The first collection of each project covers 8 or 41 weeks. Since then, the [weekly refresh](data-refresh.md) adds one folder per project and week:

```text
data/raw/microsoft-vscode/2026-09-28--2026-11-23/
    cohorts.jsonl.gz          the window, the cutoff for reruns, and when the collection ran
    runs.jsonl.gz             one line per run
    attempts.jsonl.gz         one line per attempt
    jobs.jsonl.gz             one line per job of a rerun of a failed run
    unstarted_runs.jsonl.gz   failed runs in which no job started
    recovery_times.jsonl.gz   when the failed and the first green attempt of a recovered run ended
    failed_jobs.jsonl.gz      failed jobs of the first attempt of failed runs
data/raw/microsoft-vscode/2026-11-23--2026-11-30/
    ...
```

`capture_data.py` writes the first four files. The other three are helper files: the scripts in `rerun_study` add them after the database is built from the folder, because they need to know which runs failed or turned green. A run belongs to the window in which it was created, and each run is checked against the cutoff of its own window.

| File | API | What it holds |
| --- | --- | --- |
| `runs.jsonl.gz` | REST: `/actions/workflows/{id}/runs` | Pull request runs of the workflow created in the window |
| `attempts.jsonl.gz` | REST: `/actions/runs/{id}/attempts/{n}` | Every attempt of each run |
| `jobs.jsonl.gz` | REST: `/actions/runs/{id}/attempts/{n}/jobs` | The jobs of every rerun of a failed run |
| `unstarted_runs.jsonl.gz` | GraphQL: check runs of each run | Failed runs in which no job started |
| `recovery_times.jsonl.gz` | REST: `/actions/runs/{id}/attempts/{n}` | When the failed attempt and the first green attempt ended |
| `failed_jobs.jsonl.gz` | REST: `/actions/runs/{id}/attempts/1/jobs` | Failed jobs of the first attempt of every failed run that was rerun, and of a random sample of 150 others in each window |
| `data/cohorts/*-ci-*.json.gz` | REST, the same endpoints | Snapshots of the first study, of TypeScript, Guava, and Docker Compose |

A new collection adds a folder and never changes an earlier one. The models are always rebuilt from all folders, so nothing is appended twice and no row is left behind. A dbt test checks that the windows of each workflow follow each other without a gap or an overlap.

GitHub returns at most 1,000 runs for one query. When a window reaches that limit, the collector splits it in two and asks again. It also stops if the number of results changes while it reads the pages.

### Why JSON Lines

The files used to be one JSON document per workflow, with runs, attempts, and jobs nested inside each other. JSON Lines holds one record per line, and each table has its own file:

- DuckDB reads the files directly with `read_json` and the declared type of every column. Before, about 60 lines of Python took the nested document apart.
- A reader can go through a file line by line, without holding all of it in memory.
- A damaged line spoils one record, not the whole file.
- It is the usual format for raw data from an API, in S3, BigQuery, Snowflake, and the files of a Fabric lakehouse.

The snapshots of the first study keep their old format, because their digests are published in the [analysis](analysis/three-workflow-rerun-cohort-56d.md). `scripts/run_rerun_kpis.py` still accepts such a snapshot and splits it into JSON Lines files first.

### What I keep

The raw files keep only the fields the study uses:

- Runs: ID, event, status, result, creation time, start time, number of the latest attempt, and whether a bot started it.
- Attempts: ID, status, result, start time, and whether a bot started it.
- Jobs: ID, name, runner labels, status, result, start and end time.
- Causes of random failures: the job, its run and pull request, the cause, and the names of the tests that failed. The logs themselves are not kept.

The API returns many more fields, such as the commit message, the branch, and the login of the person who started the run. Leaving them out keeps the files small, and keeps names of people out of the repository. The cost is that a new question that needs another field means collecting the data again.

### Manifest

[`data/manifest.csv`](../data/manifest.csv) lists every raw file with its source, the time it was collected, and its SHA-256 digest.

- `scripts/run_rerun_kpis.py` checks the digest of each file before it loads it. It refuses a file of this repository that changed or is not listed. Files from elsewhere, such as the test files, are not checked.
- `python scripts/write_manifest.py` updates the manifest after collecting data. Every pull request runs it with `--check`, so a raw file cannot change without the manifest.
- `cohorts.jsonl.gz` records when its collection ended. The helper files do not, so `write_manifest.py` records the time it first sees a new or changed helper file. The helper files of the first folders were split from three CSV files, and keep the time of the commit that added those files.

The pipeline loads the manifest into `rerun_input.raw_files`, and `dbt source freshness` warns when the newest file is more than 9 days old: the weekly refresh adds files every 7 days.

### Why the raw files are in git

All raw files together took about 20 MB in December 2026. In git:

- anyone who clones the repository can rebuild every number, without a cloud account or a key;
- a pull request shows when the data changed, and the manifest shows what changed;
- nothing costs money.

A data lake, such as object storage in S3, Azure, or OneLake in Microsoft Fabric, pays off when the data is too big for git. GitHub refuses files over 100 MB and recommends keeping a repository under 1 GB. If the weekly refresh brings the repository close to that, I will move the raw files to object storage and keep only the manifest in git.

## Why DuckDB

DuckDB is a database in a single file that runs inside the Python process. It stores data by column, which suits analytical queries, and it has the window functions and the median that the models need.

| Option | Why not |
| --- | --- |
| SQLite | Also a single file, but built for many small row updates. It has no median and is slower for queries over whole columns. |
| PostgreSQL | Needs a server, in CI too. That is a lot of setup for one person and a few hundred thousand rows. |
| BigQuery, Snowflake, Microsoft Fabric | Need an account, a key in CI, and money. Nobody could rebuild the numbers from a clone. [What Fabric would cost](fabric-cost.md) has the prices. |
| pandas | No SQL models, no dbt tests, and no lineage between tables. |
| Spark | Built for data spread over many machines. Here all of it fits in memory. |

DuckDB loads the data and builds and tests every model in less than a minute, in CI too, and it costs nothing. It has two drawbacks. Only one process can write to the file at a time, which does not matter here, because each build creates a new file. And Power BI cannot read DuckDB without an ODBC driver, so the report reads CSV files exported from the gold tables.

## Report tables

The `report` schema holds one table for each table of the reports. They take their numbers from the other gold tables and only shape them: they choose the columns, write results such as `Failure` instead of `failure`, and add the names of the projects from the seed [`projects.csv`](../dbt/seeds/projects.csv). The notes on the trend over time come from the seed [`trend_notes.csv`](../dbt/seeds/trend_notes.csv), which I write by hand after checking each change ([Results over time](analysis/trends-over-time.md)).

One seed is a result, not an input. [`adjust_comparisons.py`](../rerun_study/adjust_comparisons.py) wrote [`rate_comparisons.csv`](../dbt/seeds/rate_comparisons.csv) once, on December 23, 2026, because the [adjustment for many comparisons](analysis/rerun-study-protocol.md#many-comparisons) must not run again every week. As a seed, it has types and dbt tests like every other table, and the study and the project pages read it from the database.

`python scripts/export_report_data.py data/local/rerun-study.duckdb` writes each report table to `data/gold/<table>.csv`:

- one header row, UTF-8, and LF line endings;
- times in UTC in ISO 8601, such as `2026-11-23T14:05:00Z`, and dates as `2026-11-23`;
- `true` and `false` for yes and no, a dot for decimals, and an empty field for a missing value;
- rows sorted, so the same data always gives the same file.

The Power BI report and the browser report read these files, so they show the same numbers. [Power BI report](power-bi-kpi.md#where-the-data-comes-from) explains the Power Query steps and how to point the report at another folder.

Before, a script compressed the rows of each table, encoded them as Base64 text, and wrote them into the Power BI model. Nobody could read that text, and a changed number showed up in a pull request as a changed block of characters. Now a pull request shows each changed row, and CI rebuilds the files and fails if they differ.

### CSV or Parquet

| | CSV | Parquet |
| --- | --- | --- |
| Read it | In any editor or on GitHub | Only with a tool, such as DuckDB or pandas |
| A pull request shows | Each changed row | That a binary file changed |
| Column types | None. Power Query sets them in a step. | Kept in the file |
| Size | About 18 MB for all tables in December 2026 | Smaller |

I chose CSV, because the files are in git and small, and seeing what changed in a pull request matters more than the size. Typing the columns in Power Query is one step per table, and the CSV format above leaves no doubt about how to read a value. If the files grow too big for git, Parquet in object storage is the next step, together with the raw files.

## Tests

| Layer | Tests |
| --- | --- |
| Raw | The digest of each file. Primary keys on most raw tables stop a file from loading twice. |
| Bronze | The key of each view, and that every run belongs to a workflow, every attempt to a run, and every job to an attempt. Unknown GitHub status values and duplicate attempts only warn, because silver leaves such runs out as `incomplete_or_inconsistent_history`. |
| Silver | Keys, links between models, and the allowed values of `eligibility` and `start_attribution`. |
| Gold | Keys, required columns, allowed values, and SQL that recalculates the main numbers from the raw tables. |

Every column of the gold tables is described in [`_rerun__models.yml`](../dbt/models/marts/rerun/_rerun__models.yml).

When I split the models into layers, I compared every gold table row by row with the same table built from the previous version. Both `except all` directions were empty for all 16 tables, and the Power BI data, the project pages, and the website did not change.

## Rebuild

```console
python scripts/write_manifest.py --check
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
```

[Weekly data refresh](data-refresh.md) runs the whole collection and rebuild in order.

To see the layers, open the database in DuckDB:

```sql
select schema_name, table_name from duckdb_tables() order by all;
select schema_name, view_name from duckdb_views() where not internal order by all;
```
