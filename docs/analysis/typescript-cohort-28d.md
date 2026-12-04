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

The empty listings came from 207 attempts with a `failure` conclusion and 264 with `action_required`. I noted the 207 here, but I did not see until later that they [are not real failures](rerun-study-results.md#a-quarter-of-the-failed-runs-never-started). The one job excluded from the replay reported `status=in_progress` and `conclusion=success` with a completion timestamp. I confirmed the same values through the attempt listing and through the individual job endpoint. [Source job](https://github.com/microsoft/TypeScript/actions/runs/41101853386/job/124221178219)

The snapshot retains that row. The collector and offline replay preserve it in `ingestion.job_exclusions` because `raw.jobs` requires a completed status and a recorded conclusion. It remains a coverage exception for job-time analysis. A successful empty listing confirms that GitHub returned zero rows. Actual job time for that attempt remains unknown.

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

The replay takes about 15 minutes. I use a new or empty output directory. I compare a two-week incremental bootstrap followed by an incremental continuation (with the default seven-day lookback), a database seeded with the second half and backfilled with the first half, and a clean rebuild across all four weeks. I use the same frozen API responses for each mode and reapply the full-window backfill to check that it updates zero runs. The script writes `reconciliation.json` with membership differences, coverage counts, excluded job keys, and ordered row fingerprints for all three DuckDB tables.

I loaded 818 runs in the incremental bootstrap and added 760 in the continuation. I seeded the backfill database with 760 runs and added the 818 earlier runs. Repeating the backfill changed zero runs. I matched the row counts and SHA-256 fingerprints of all three modes for 1,578 runs, 1,701 attempts, and 32,517 jobs.

## Run-level rerun and recovery rates

All 1,578 runs in the 28-day TypeScript cohort qualified for analysis. Each Run ID counts once. First attempts ended in `failure` for 404 runs, `success` for 905, `action_required` for 264, and `cancelled` for 5.

| Metric | Numerator | Denominator | Rate |
| --- | ---: | ---: | ---: |
| Rerun after initial failure | 10 | 404 | 2.48% |
| Recovery after initial failure | 9 | 404 | 2.23% |
| Recovery among rerun initial failures | 9 | 10 | 90.00% |

With 10 rerun initial failures in this window, one recovery changes the last rate by 10 percentage points.

I used the final unfiltered API listing to define the cohort. The models join that list to the captured attempt histories and report exclusions by reason. Unfinished runs, incomplete or inconsistent attempt sequences, missing or inconsistent start times, and unknown outcomes for attempts that started before the cutoff count as unresolved. A first attempt starting at or after the cutoff also excludes the run. Rates with a zero denominator return `NULL`.

Rebuild the metrics and run the independent SQL comparison from the frozen snapshot.

```sh
python scripts/run_rerun_kpis.py data/cohorts/typescript-ci-2026-10-26--2026-11-23.json.gz
```

The command writes `data/local/rerun-kpis.duckdb`. Use `analytics.rerun_run_outcomes` to inspect individual runs and `analytics.rerun_workflow_kpis` for workflow totals, denominators, and rates. I checked the results against [independent SQL](../../dbt/tests/rerun_kpis_match_independent_sql.sql) and [fixture tests](../../tests/test_rerun_kpis.py).

### API changes on a second read

I repeated the full read on December 2, 2026 UTC. Run membership, attempt numbers, and all 32,518 captured job rows matched. GitHub revised the first attempt conclusion from `action_required` to `failure` for four runs with no rerun (`41442057406`, `41444682059`, `41448521357`, and `41494250018`). The newer read had 408 initial failures, giving 10/408 (2.45%) rerun and 9/408 (2.21%) recovery after initial failure. Recovery among reruns stayed at 9/10, and the job-time totals stayed the same. The tables on this page show the frozen December 1 snapshot.

## Job execution time on reruns

| Scope | Rerun attempts | Eligible job rows | Job execution seconds |
| --- | ---: | ---: | ---: |
| All qualifying reruns | 123 | 3,014 | 1,843,712 |
| Reruns after an initial failure | 10 | 38 | 20,669 |

All 123 attempt listings returned job rows. All 3,435 rows had both timestamps. The model attributed 3,015 starts to their listed attempts and classified 420 rows as carried forward. The duration sum excludes those 420 rows and one job with status `in_progress` and conclusion `success`. The table sums execution time across jobs, including jobs that ran in parallel.

Runs whose first attempt reported `action_required` accounted for 110 rerun attempts and 1,822,805 job execution seconds (98.87% of the total). GitHub returned an empty job listing for those first attempts. The aggregate measures execution in later attempts. Confirming that a job ran in an earlier attempt requires separate evidence.

The model compares job and attempt start times even when a carried-forward row has a different Job ID. A missing start or one earlier than run creation leaves the attribution unknown. For jobs attributed to the attempt, durations require a completed status, a conclusion of `success`, `failure`, `cancelled`, or `timed_out`, and an end later than the start. A workflow with zero eligible job rows has a `NULL` duration total. The workflow summary tracks missing and empty listings separately.

### Source example

I compared all 24 job rows in attempt 3 of Run ID `40925931093` with the live API. The attempt started at `2026-11-09T20:29:07Z`. Of the 24 rows, 22 started earlier. Jobs `129418773769` and `129419489308` contributed 71 and 4 seconds, respectively. Independent SQL matched the job keys and the 75-second total. [TypeScript CI attempt 3](https://github.com/microsoft/TypeScript/actions/runs/40925931093/attempts/3)

The build command above also produces `analytics.rerun_job_outcomes` and `analytics.rerun_workflow_job_time`. Query the first table with `run_id = 40925931093 and run_attempt = 3` to trace the example row by row. [Independent job-time SQL](../../dbt/tests/rerun_job_time_matches_independent_sql.sql)

### Elapsed time to recovery

I checked the attempt-detail endpoint for the first failure and first qualifying success in each of the 9 recovered runs. The API returned an attempt start and an `updated_at` value for all 18 attempts. It provided a verified attempt end for 0 of 18 attempts, leaving 0 of 9 pairs usable. The elapsed recovery metric is unavailable. Job completion and record update timestamps do not establish when the workflow attempt ended. [GitHub attempt endpoint](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run-attempt)
