# Data architecture

This page explains how the data gets from GitHub to the reports, why it is split into layers, and why I chose the tools I did.

```text
GitHub REST and GraphQL APIs
        │  Python collectors in rerun_study/
        ▼
Raw files in git: data/cohorts/*.json.gz, rerun_study/*.csv, data/manifest.csv
        │  scripts/run_rerun_kpis.py checks each SHA-256 digest and loads the files
        ▼
DuckDB  rerun_input  ──►  staging  ──►  intermediate  ──►  analytics
        raw tables        bronze        silver             gold
                                                              │
        Power BI report, project pages, browser report  ◄─────┘
```

## Layers

| Layer | dbt folder | Schema | Stored as | What it does |
| --- | --- | --- | --- | --- |
| Raw | none, loaded by Python | `rerun_input` | tables | The data as collected. Python only checks and loads it. |
| Bronze | `dbt/models/staging` | `staging` | views | One view per raw table. It selects and names the columns, with no logic. |
| Silver | `dbt/models/intermediate` | `intermediate` | tables | Joins runs, attempts, and jobs to the window of their workflow and classifies them. For example, it decides which runs are eligible and which jobs were kept from an earlier attempt. |
| Gold | `dbt/models/marts` | `analytics` | tables | The tables that the reports read. |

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

The gold names did not change. The Power BI model, the website, the project pages, and the analysis documents read them, and new names would break them for no gain. I did not add `fct_` and `dim_` prefixes either: the gold tables are tables for reports, not a star schema. The Power BI model defines its own relationships.

## Raw files

### What I collect

All collectors are in [rerun_study](../rerun_study/README.md). They resume after an interruption, wait out the rate limit, and retry temporary server errors.

| File | API | What it holds |
| --- | --- | --- |
| `data/cohorts/*-pull-requests-*.json.gz` | REST: `/actions/workflows/{id}/runs`, `/actions/runs/{id}/attempts/{n}`, `/actions/runs/{id}/attempts/{n}/jobs` | Pull request runs of a workflow in the window, every attempt of each run, and the jobs of every rerun of a failed run |
| `data/cohorts/*-ci-*.json.gz` | REST, the same endpoints | Runs of the first study, of TypeScript, Guava, and Docker Compose |
| `rerun_study/recovery_times.csv` | REST: `/actions/runs/{id}/attempts/{n}` | When the failed attempt and the first green attempt ended |
| `rerun_study/failed_jobs.csv` | REST: `/actions/runs/{id}/attempts/1/jobs` | Failed jobs of the first attempt of failed runs |
| `rerun_study/unstarted_runs.csv` | GraphQL: check runs of each run | Failed runs in which no job started |

GitHub returns at most 1,000 runs for one query. When a window reaches that limit, the collector splits it in two and asks again. It also stops if the number of results changes while it reads the pages.

### What I keep

The snapshots keep only the fields the study uses:

- Runs: ID, event, status, result, creation time, start time, number of the latest attempt, and whether a bot started it.
- Attempts: ID, status, result, start time, and whether a bot started it.
- Jobs: ID, name, runner labels, status, result, start and end time.

The API returns many more fields, such as the commit message, the branch, and the login of the person who started the run. Leaving them out keeps the files small, 10 MB for all of them, and keeps names of people out of the repository. The cost is that a new question that needs another field means collecting the data again.

### Manifest

[`data/manifest.csv`](../data/manifest.csv) lists every raw file with its source, the time it was collected, and its SHA-256 digest.

- `scripts/run_rerun_kpis.py` checks the digest of each file before it loads it. It refuses a file of this repository that changed or is not listed. Files from elsewhere, such as the test files, are not checked.
- `python scripts/write_manifest.py` updates the manifest after collecting data. Every pull request runs it with `--check`, so a raw file cannot change without the manifest.
- The snapshots record when their collection ended. The CSV files do not, so for them I used the time of the commit that added the current file. From now on, `write_manifest.py` records the current time when a CSV file changes.
- `.gitattributes` keeps the CSV files with LF line endings on every system. Otherwise Git on Windows could change their bytes and their digests.

The pipeline loads the manifest into `rerun_input.raw_files`, and `dbt source freshness` warns when the newest file is more than 35 days old. It only warns until the monthly refresh exists ([#65](https://github.com/DanR-ghub/ci-reliability-analytics/issues/65)).

### Why the raw files are in git

All raw files together take about 10 MB. In git:

- anyone who clones the repository can rebuild every number, without a cloud account or a key;
- a pull request shows when the data changed, and the manifest shows what changed;
- nothing costs money.

A data lake, such as object storage in S3, Azure, or OneLake in Microsoft Fabric, pays off when the data is too big for git. GitHub refuses files over 100 MB and recommends keeping a repository under 1 GB. If the monthly refresh brings the repository close to that, I will move the raw files to object storage and keep only the manifest in git.

## Why DuckDB

DuckDB is a database in a single file that runs inside the Python process. It stores data by column, which suits analytical queries, and it has the window functions and the median that the models need.

| Option | Why not |
| --- | --- |
| SQLite | Also a single file, but built for many small row updates. It has no median and is slower for queries over whole columns. |
| PostgreSQL | Needs a server, in CI too. That is a lot of setup for one person and a few hundred thousand rows. |
| BigQuery, Snowflake, Microsoft Fabric | Need an account, a key in CI, and money. Nobody could rebuild the numbers from a clone. |
| pandas | No SQL models, no dbt tests, and no lineage between tables. |
| Spark | Built for data spread over many machines. Here all of it fits in memory. |

DuckDB loads the data and builds and tests every model in less than a minute, in CI too, and it costs nothing. It has two drawbacks. Only one process can write to the file at a time, which does not matter here, because each build creates a new file. And Power BI cannot read DuckDB without an ODBC driver, so the report reads data exported from the gold tables ([#64](https://github.com/DanR-ghub/ci-reliability-analytics/issues/64)).

## CSV or Parquet for Power BI

Issue [#64](https://github.com/DanR-ghub/ci-reliability-analytics/issues/64) decides the format of the exported gold tables. CSV can be read in any editor, and a pull request shows each changed row. But a CSV file has no column types, so Power Query has to set them in an explicit step. Parquet keeps the types and is smaller, but it is a binary file, and a pull request cannot show what changed in it.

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

To see the layers, open the database in DuckDB:

```sql
select schema_name, table_name from duckdb_tables() order by all;
select schema_name, view_name from duckdb_views() where not internal order by all;
```
