# Rerun study protocol

When a CI run on a pull request fails, how often does a rerun turn it green, and how does that differ between projects? I fix the sample and the measures here before collecting the data.

This study replaces the [three-workflow cohort](three-workflow-rerun-cohort-56d.md) as the main analysis. That cohort held 57 rerun failures in 56 days, 2 of them in Guava. The sample was too small to compare projects.

## Sample

I looked at pull request runs from September 15–17, 2026 in 40 well-known repositories across four language groups. Those days fall outside the study window. For each workflow I counted the failed runs that were rerun and left the rerun outcomes unread. I kept the two repositories with the highest count for a single workflow in each group.

| Group | Repository | Workflow | ID | Failed runs rerun in 3 days |
| --- | --- | --- | ---: | ---: |
| TypeScript and JavaScript | `vercel/next.js` | `build_and_test.yml` | 57419851 | 80 |
| TypeScript and JavaScript | `microsoft/vscode` | `pr.yml` | 4196599 | 49 |
| Java | `trinodb/trino` | `ci.yml` | 1077735 | 27 |
| Java | `netty/netty` | `ci-pr.yml` | 4451519 | 10 |
| Go | `moby/moby` | `test.yml` | 26704268 | 20 |
| Go | `containerd/containerd` | `ci.yml` | 962330 | 11 |
| Python | `apache/airflow` | `ci-amd.yml` | 160036866 | 17 |
| Python | `python/cpython` | `build.yml` | 6676 | 11 |

The VS Code count is a minimum, because GitHub returns at most 1,000 runs per search.

The sample favors projects that rerun often. The results describe these eight workflows. Two workflows per group give variety and are too few to compare languages.

## Window and eligibility

Runs were triggered by `pull_request` and created in `[2026-09-28T00:00:00Z, 2026-11-23T00:00:00Z)`. Attempts count if they started before `2026-11-30T00:00:00Z`. I include every run in the window and apply the eligibility rules of the [cohort protocol](rerun-cohort-v0.2.md#eligibility-and-observation-limits).

## Measures

| Measure | Numerator | Denominator |
| --- | --- | --- |
| Recovery among reruns (primary) | Failed runs with a later successful attempt | Failed runs that were rerun |
| Rerun rate | Failed runs that were rerun | Failed runs |
| Recovery after failure | Failed runs with a later successful attempt | Failed runs |

A failed run is one whose first attempt concluded with `failure`. Each Run ID counts once. I report every workflow separately with its counts and 95% Wilson intervals. A zero denominator leaves the rate blank.

I also sum the execution time of jobs that started in rerun attempts of failed runs. I collect job listings for those attempts only. The duration rules follow the [cohort protocol](rerun-cohort-v0.2.md#job-time-and-elapsed-recovery).
