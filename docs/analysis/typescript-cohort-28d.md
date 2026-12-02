# TypeScript CI 28-day cohort

I collected workflow `73` (CI) in `microsoft/TypeScript`. I included runs created from `2026-10-26T00:00:00Z` up to `2026-11-23T00:00:00Z`, using an inclusive start and an exclusive end. I used `2026-11-30T00:00:00Z` as the exclusive attempt-start cutoff. I captured the original attempt numbering and job lists, including attempts after the cutoff. The outcome fields reflect what GitHub returned at retrieval. [Cohort protocol](rerun-cohort-v0.2.md)

## What GitHub returned

| Observation | Count |
| --- | ---: |
| Runs in each independent listing and the collector index | 1,578 |
| Complete attempt histories | 1,578 |
| First attempts starting before the cutoff | 1,578 |
| Later attempts starting before the cutoff | 123 |
| Attempts at or after the cutoff, or with an unknown start | 0 |
| Attempt job listings | 1,701 |
| Successful API responses with an empty job listing | 471 |
| Job rows in the snapshot | 32,518 |
| Job rows excluded from the DuckDB replay | 1 |

I collected the data on December 1, 2026, from `19:28:57Z` to `19:43:35Z`. The two independent listings and the completed-run index agreed on all Run IDs and captured run fields. The weekly counts were 336, 482, 365, and 395. I found 1,167 `pull_request` runs, 216 `merge_group` runs, and 195 `push` runs. Every run was completed at retrieval. I found no unavailable runs, incomplete attempt histories, or duplicate keys.

The empty listings came from 207 attempts with a `failure` conclusion and 264 with `action_required`. The one job excluded from the replay reported `status=in_progress` and `conclusion=success` with a completion timestamp. I confirmed the same values through the attempt listing and through the individual job endpoint. [Source job](https://github.com/microsoft/TypeScript/actions/runs/41101853386/job/124221178219)

I kept that row in the snapshot. The offline replay reports its key and excludes it from DuckDB because the current `raw.jobs` schema requires a completed status and a recorded conclusion. I treat that row as a coverage exception for job-time analysis. A successful response with an empty job list means GitHub reported zero rows. I cannot use it to establish how much work ran.

## How I checked the cohort

I recorded UTC intervals for the first unfiltered enumeration, the completed-run index, the attempt and job reads, and the final unfiltered enumeration inside the snapshot. I compared the normalized run fields across the three enumerations and recorded one observation for each attempt and job listing. I listed four adjacent seven-day ranges with `gh api --paginate --slurp` and no event or status filter. For each range, I verified that the number of distinct IDs matched the API's `total_count`. This is the first range as a standalone command.

```sh
gh api --method GET repos/microsoft/TypeScript/actions/workflows/73/runs -f "created=2026-10-26T00:00:00Z..2026-11-01T23:59:59Z" -F per_page=100 --paginate --slurp
```

I repeated the same request for UTC start dates November 2, 9, and 16, with inclusive end times November 8, 15, and 22 at `23:59:59Z`. I used the existing Python collector's paginated `status=completed` index and its attempt-detail and per-attempt jobs requests, with up to eight workers and a shared request pace. I requested every attempt from `1` through the index's `run_attempt`, checked run and attempt IDs, and compared the job count and unique job IDs with each listing's total. [Workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs) · [Attempt jobs API](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt)

I can also inspect one captured attempt directly using these commands.

```sh
gh api repos/microsoft/TypeScript/actions/runs/41101853386/attempts/2
gh api "repos/microsoft/TypeScript/actions/runs/41101853386/attempts/2/jobs?per_page=100" --paginate --slurp
```

## Reproduce the offline check

I saved [the normalized snapshot](../../data/cohorts/typescript-ci-2026-10-26--2026-11-23.json.gz) and [the expected reconciliation](../../data/cohorts/typescript-ci-2026-10-26--2026-11-23-validation.json). The snapshot contains the three enumerations and the observed run, attempt, and job keys, statuses, conclusions, and analysis timestamps. It contains no job logs or credentials. A fresh API read can observe different results.

The compressed snapshot has SHA-256 `63646807ad0aef15a92cc960f3835452fceae3c02771dc0612b770f224989a6a`.

```sh
python -m pip install -r requirements.txt
python scripts/replay_rerun_cohort.py data/cohorts/typescript-ci-2026-10-26--2026-11-23.json.gz --output-dir data/local/typescript-cohort-validation
```

I use a new or empty output directory. I compare a two-week incremental bootstrap followed by an incremental continuation (with the default seven-day lookback), a database seeded with the second half and backfilled with the first half, and a clean rebuild across all four weeks. I use the same frozen API responses for each mode and reapply the full-window backfill to check that it updates zero runs. The script writes `reconciliation.json` with membership differences, coverage counts, excluded job keys, and ordered row fingerprints for all three DuckDB tables.

I loaded 818 runs in the incremental bootstrap and added 760 in the continuation. I seeded the backfill database with 760 runs and added the 818 earlier runs. Repeating the backfill changed zero runs. I matched the row counts and SHA-256 fingerprints of all three modes for 1,578 runs, 1,701 attempts, and 32,517 jobs.

## Run-level rerun and recovery rates

I counted each eligible Run ID once. In the 28-day TypeScript cohort I observed 1,578 runs and found all 1,578 eligible. I excluded zero runs and found zero unresolved runs. The first attempt concluded with `failure` in 404 runs, `success` in 905, `action_required` in 264, and `cancelled` in 5.

| Metric | Numerator | Denominator | Rate |
| --- | ---: | ---: | ---: |
| Rerun after initial failure | 10 | 404 | 2.48% |
| Recovery after initial failure | 9 | 404 | 2.23% |
| Recovery among rerun initial failures | 9 | 10 | 90.00% |

I observed only 10 rerun initial failures in this workflow and window. Each additional recovery among those 10 runs would change the third rate by 10 percentage points.

I use the final unfiltered API listing as the run membership and join it to the captured attempt histories. I classify runs with an unfinished status at retrieval, an incomplete or inconsistent sequence, a missing or inconsistent attempt start, or an unresolved outcome before the cutoff as unresolved. I count them among exclusions alongside runs whose first attempt started at or after the cutoff. I report each reason separately. I use `NULL` for any rate with a zero denominator.

I can rebuild these metrics and run the independent SQL comparison with the frozen snapshot alone.

```sh
python scripts/run_rerun_kpis.py data/cohorts/typescript-ci-2026-10-26--2026-11-23.json.gz
```

I read run-level classifications from `analytics.rerun_run_outcomes` and workflow totals, denominators, and rates from `analytics.rerun_workflow_kpis` in `data/local/rerun-kpis.duckdb`. I verify the results with [an independent SQL calculation](../../dbt/tests/rerun_kpis_match_independent_sql.sql) and [fixture tests](../../tests/test_rerun_kpis.py).
