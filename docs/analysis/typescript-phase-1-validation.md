# TypeScript Phase 1 validation

The 28-day TypeScript cohort passed the checks for expansion. I propose using the same measurement rules in Phase 2 once this review is approved. [Analysis protocol](rerun-cohort-v0.2.md)

## Reproducibility

The input is workflow `73` in `microsoft/TypeScript`. Run creation falls in `[2026-10-26T00:00:00Z, 2026-11-23T00:00:00Z)`. Attempts must start before `2026-11-30T00:00:00Z`. The results describe conclusions visible when I retrieved the cohort.

| Check | Result |
| --- | --- |
| Membership versus the independent API listing | All 1,578 Run IDs matched. All runs qualified, with 1,701 attempt records and no unresolved run histories. |
| Frozen ingestion replay | Incremental loading, backfill, and a clean rebuild produced the same row fingerprints for runs, attempts, and 32,517 raw job rows. All three kept the same excluded job in the ingestion store. A repeated backfill updated zero runs. |
| Independent run-level SQL | 404 initial failures, 10 rerun initial failures, and 9 recoveries in the December 1 snapshot. |
| Independent job-level SQL | 123 qualifying reruns, 3,014 eligible job rows and 1,843,712 job execution seconds. Reruns after an initial failure contributed 20,669 seconds. |

The [frozen snapshot](../../data/cohorts/typescript-ci-2026-10-26--2026-11-23.json.gz) and [expected reconciliation](../../data/cohorts/typescript-ci-2026-10-26--2026-11-23-validation.json) are checked in. The [cohort report](typescript-cohort-28d.md#reproduce-the-offline-check) gives the commands for replay and dbt. The dbt build runs the independent [rate check](../../dbt/tests/rerun_kpis_match_independent_sql.sql) and [job-duration check](../../dbt/tests/rerun_job_time_matches_independent_sql.sql).

## Source traces

I checked each linked Run ID, all its attempt records, and each attempt's paginated job listing against the API.

| Source | What the records show |
| --- | --- |
| [Run 40252630782](https://github.com/microsoft/TypeScript/actions/runs/40252630782) | A single failed attempt stays in the initial-failure denominator. The job listing is empty. |
| [Run 40976539784](https://github.com/microsoft/TypeScript/actions/runs/40976539784) | A failure followed by a success counts as one recovered run. Each attempt lists 25 jobs. |
| [Run 44569775007](https://github.com/microsoft/TypeScript/actions/runs/44569775007) | Two failed attempts count as one rerun initial failure. Each attempt lists 17 jobs. |
| [Run 40925931093, attempt 3](https://github.com/microsoft/TypeScript/actions/runs/40925931093/attempts/3) | Of 24 listed jobs, 22 started before this attempt. Jobs `129418773769` and `129419489308` contribute 71 and 4 seconds. |
| [Job 124221178219](https://github.com/microsoft/TypeScript/actions/runs/41101853386/job/124221178219) | The API reports `in_progress` and `success` together. The ingestion store preserves the row as an exclusion. The job duration aggregate omits it. |
| [Run 41442057406](https://github.com/microsoft/TypeScript/actions/runs/41442057406) | GitHub revised attempt 1 from `action_required` to `failure`. The Run ID and attempt number stayed the same. |

The [fixture checks](../../tests/test_rerun_kpis.py) cover attempts on the cutoff boundary, incomplete histories, carried-forward jobs with different IDs, skipped jobs, unusable timestamps, and zero denominators. The [ingestion regressions](../../tests/test_typescript_cohort.py) cover conflicting job status and a revised conclusion with the same attempt number.

## Limits on interpretation

The December 2 reread returned the same Run IDs, attempt numbers, and all 32,518 job rows. Four conclusions changed on runs without reruns. This moved the rerun rate from 10/404 (2.48%) to 10/408 (2.45%), and recovery after initial failure from 9/404 (2.23%) to 9/408 (2.21%). Recovery among reruns stayed at 9/10. Each recovery accounts for 10 percentage points in that last rate.

The frozen cohort has 471 empty job listings. All 123 qualifying reruns had job rows, and all 3,435 of those rows had both job timestamps. The total includes parallel executions and includes 1,822,805 seconds from runs whose first attempt reported `action_required`. The initial-failure subset gives the job time specific to the failure question. Elapsed recovery remains unavailable because the API supplied verified attempt ends for 0 of the 18 boundary attempts.

## Phase 2 scope

The 56-day preflight covered the shared run-creation window `[2026-09-28T00:00:00Z, 2026-11-23T00:00:00Z)`. It reconciled listing counts and unique Run IDs in eight UTC weeks for each source.

| Workflow | Run IDs listed |
| --- | ---: |
| Microsoft TypeScript, `73` | 3,127 |
| Google Guava, `6794244` | 457 |
| Docker Compose, `12764968` | 791 |

The full collection in [#34](https://github.com/DanR-ghub/ci-reliability-analytics/issues/34) will use dated snapshots, resumable batches, the common cutoff, and separate coverage and rates for each workflow. The preflight counts measure listing coverage. The pytest fixture remains a regression control.
