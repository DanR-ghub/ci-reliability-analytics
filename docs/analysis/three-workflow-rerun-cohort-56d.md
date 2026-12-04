# CI reruns across three workflows over 56 days

I tracked how often a failed CI run was rerun, how often a rerun succeeded, and how much job execution time later attempts recorded. I included runs created in `[2026-09-28T00:00:00Z, 2026-11-23T00:00:00Z)` across one workflow each in TypeScript, Guava, and Docker Compose. Later attempts qualify if they started before `2026-11-30T00:00:00Z`. Conclusions reflect what GitHub reported at retrieval, so an attempt that started before the cutoff can have finished later. [Analysis protocol](rerun-cohort-v0.2.md)

Only 57 failed runs were rerun here, too few to compare the projects. I then studied [ten projects with more reruns](rerun-study-results.md).

## Reruns and recovery

| Workflow | ID | Rerun after failure | Recovery after failure | Recovery among reruns |
| --- | ---: | ---: | ---: | ---: |
| TypeScript | 73 | 14/908 (1.54%) | 13/908 (1.43%) | 13/14 (92.86%) |
| Guava | 6794244 | 2/70 (2.86%) | 2/70 (2.86%) | 2/2 (100.00%) |
| Docker Compose | 12764968 | 41/165 (24.85%) | 33/165 (20.00%) | 33/41 (80.49%) |

I count each Run ID once per rate. An initial failure means attempt 1 concluded with `failure`. Recovery means a later qualifying attempt of the same run reported `success` at retrieval. Each source represents one workflow and its own mix of trigger events. I report the rates separately. A zero denominator yields `NULL`.

Docker Compose reran 41 of 165 initial failures, the highest observed rerun rate in this sample. Guava's 100% recovery among reruns represents two rerun initial failures. In TypeScript, one recovery accounts for 7.14 percentage points of the rate among reruns. The small denominators and different trigger mixes limit comparisons between workflows.

> **Correction, December 4, 2026:** many of these failed runs [never started a job](rerun-study-results.md#a-quarter-of-the-failed-runs-never-started): 592 in TypeScript, 53 in Guava, and 53 in Docker Compose. Without them, the rerun rates are 14/316 (4.4%), 2/17 (11.8%), and 41/112 (36.6%). Recovery among reruns does not change. The tables and the frozen checks keep the original numbers.

## Job execution time

| Workflow | All rerun attempts | Eligible jobs | Job seconds | Rerun attempts after failure | Eligible jobs after failure | Job seconds after failure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TypeScript | 240 | 5,734 | 3,126,334 | 14 | 46 | 23,253 |
| Guava | 15 | 148 | 97,098 | 2 | 19 | 14,302 |
| Docker Compose | 94 | 2,406 | 322,917 | 48 | 131 | 20,144 |

| Workflow | Rerun job rows | Rows with both timestamps | Carried-forward rows | All excluded rows | Empty rerun listings | Missing rerun listings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TypeScript | 6,243 | 6,243 | 508 | 509 | 0 | 0 |
| Guava | 181 | 181 | 3 | 33 | 0 | 0 |
| Docker Compose | 5,165 | 5,165 | 2,630 | 2,759 | 0 | 0 |

I add `completed_at - started_at` for valid job rows that started within the attempt. Each duration requires a completed status, a qualifying conclusion, and an end later than its start. Parallel jobs each contribute their full duration. I exclude rows carried forward from an earlier attempt. An empty listing confirms the API returned zero job rows for that attempt.

In TypeScript, 223 rerun attempts on runs that began with `action_required` account for 3,102,843 of the 3,126,334 job seconds across all reruns. Reruns after a first-attempt `failure` account for 23,253 seconds. The failure subset isolates job execution associated with the project's failure question.

Beyond carried-forward jobs, I excluded one TypeScript row with a nonterminal status, 30 Guava rows and 117 Docker Compose rows with ineligible conclusions, and 12 Docker Compose rows with nonpositive durations. Every captured rerun job row had both timestamps.

On December 3, 2026 (UTC), I checked attempt 1 and the first qualifying successful attempt for all 48 recoveries. The public attempt endpoint provided a verified completion timestamp for zero of the 96 boundary attempts. The exact time between the end of the first failed attempt and the end of the first successful rerun remains unavailable. For the ten projects I [estimate it](rerun-study-results.md#how-long-until-the-run-is-green). [Attempt endpoint](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run-attempt) · [Research follow-up](https://github.com/DanR-ghub/ci-reliability-analytics/issues/42)

## Coverage and source checks

| Workflow | Listed runs | Eligible runs | Attempts | Job rows | Empty job listings | Missing job listings | Attempts at or after cutoff |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TypeScript | 3,127 | 3,127 | 3,367 | 59,648 | 961 | 0 | 0 |
| Guava | 457 | 457 | 472 | 4,674 | 75 | 0 | 0 |
| Docker Compose | 791 | 791 | 885 | 38,402 | 130 | 0 | 0 |

All 4,375 listed runs qualified. I reconciled 4,724 attempts and 102,724 job rows, with every attempt numbered and every job listing accounted for. The classification and exclusion counts are available in the validation manifest.

- **TypeScript** recorded 386 `merge_group`, 2,396 `pull_request`, and 345 `push` runs. First attempts concluded with `action_required` for 369 runs, `cancelled` for 132, `failure` for 908, and `success` for 1,718.
- **Guava** recorded 351 `pull_request` and 106 `push` runs. First attempts concluded with `action_required` for 22 runs, `cancelled` for 8, `failure` for 70, and `success` for 357.
- **Docker Compose** recorded 626 `pull_request` and 165 `push` runs. First attempts concluded with `action_required` for 71 runs, `cancelled` for 79, `failure` for 165, and `success` for 476.

I enumerated each workflow in eight consecutive UTC weeks with `gh api --paginate --slurp`, with no status or event filter. I matched the row count and distinct Run IDs to `total_count` in every week and compared the unfiltered responses from before and after the detail read with the collector's paginated `status=completed` index. Here is the first week's request for TypeScript.

```sh
gh api --method GET repos/microsoft/TypeScript/actions/workflows/73/runs -f "created=2026-09-28T00:00:00Z..2026-10-04T23:59:59Z" -F per_page=100 --paginate --slurp
```

I checked that the two run listings agreed before using them as attempt 1 metadata for single-attempt runs. Within each workflow, I probed the oldest and newest single-attempt runs in each week, trigger, and conclusion group against the attempt endpoint. I fetched each numbered attempt separately for newly read multi-attempt histories. For each newly read history, I requested jobs from the numbered attempt's endpoint and reconciled page totals and IDs. [Workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs) · [Attempt jobs API](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt)

| Workflow | Reused histories | Single-attempt metadata from index | Histories read from attempt endpoint | Single-attempt probes |
| --- | ---: | ---: | ---: | ---: |
| TypeScript | 1,574 | 1,433 | 120 | 100 |
| Guava | 0 | 443 | 14 | 62 |
| Docker Compose | 0 | 704 | 87 | 96 |

I retained attempt and job detail from the December 2 reread of the 28-day TypeScript cohort for 1,574 overlapping runs. Their run IDs, attempt counts, final status and conclusion, start timestamps, and other recorded run fields agreed in both 56-day indexes. The underlying detail for those runs comes from `20:35:35Z` to `20:49:43Z` on December 2. I read the detail again for four overlapping runs whose conclusion changed from `action_required` to `failure` across the reads. Three of those changes appeared between the first and final 56-day listings. Run membership stayed the same. [December 2 TypeScript reread](typescript-cohort-28d.md#api-changes-on-a-second-read)

Both unfiltered Guava listings returned Run ID `44602329601` as completed with `success`. The full-window and weekly `status=completed` queries omitted it. I confirmed the run directly, reconciled it into the completed index, and verified its attempt history and job listing. [Guava run](https://github.com/google/guava/actions/runs/44602329601)

## Reproduce the offline results

I saved the normalized inputs and their SHA-256 digests, UTC retrieval intervals, weekly counts, and expected results. The archives contain workflow and run identifiers, status and conclusion fields, and the timestamps used in the analysis. [TypeScript snapshot](../../data/cohorts/typescript-ci-2026-09-28--2026-11-23.json.gz) · [Guava snapshot](../../data/cohorts/guava-ci-2026-09-28--2026-11-23.json.gz) · [Docker Compose snapshot](../../data/cohorts/docker-compose-ci-2026-09-28--2026-11-23.json.gz) · [Validation manifest](../../data/cohorts/phase-2-2026-09-28--2026-11-23-validation.json)

```sh
python -m pip install -r requirements.txt
python scripts/run_rerun_kpis.py data/cohorts/typescript-ci-2026-09-28--2026-11-23.json.gz data/cohorts/guava-ci-2026-09-28--2026-11-23.json.gz data/cohorts/docker-compose-ci-2026-09-28--2026-11-23.json.gz --output data/local/phase2-kpis.duckdb
python -m unittest discover -s tests -p test_three_workflow_cohorts.py -v
```

The build produces `analytics.rerun_workflow_kpis` and `analytics.rerun_workflow_job_time` for the results by workflow. `analytics.rerun_run_outcomes` and `analytics.rerun_job_outcomes` expose the underlying classifications. I rebuilt from the frozen inputs and compared every run outcome and qualifying rerun job classification with an independent Python calculation. The build also runs the independent SQL tests for rates and job time. The regression test checks the three archive hashes and each workflow's expected counts, rates, and durations. [Run-level SQL check](../../dbt/tests/rerun_kpis_match_independent_sql.sql) · [Job-level SQL check](../../dbt/tests/rerun_job_time_matches_independent_sql.sql) · [Regression test](../../tests/test_three_workflow_cohorts.py)
