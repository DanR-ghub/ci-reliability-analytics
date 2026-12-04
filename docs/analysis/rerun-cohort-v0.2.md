# CI rerun analysis protocol

I want to measure how often a failed CI run is rerun, how often it recovers, and how much job execution time is repeated. I fix the scope and rules here before running the cohort analysis.

This protocol covers the first study, with three projects. The later study of ten projects has [its own protocol](rerun-study-protocol.md).

## Sources and UTC windows

| Source | Workflow ID | Phase |
| --- | ---: | --- |
| `microsoft/TypeScript` | `73` | 1 and 2 |
| `google/guava` | `6794244` | 2 |
| `docker/compose` | `12764968` | 2 |

| Phase | Duration | Run creation start, inclusive | Run creation end, exclusive |
| --- | ---: | --- | --- |
| 1. Validate on TypeScript | 28 days | `2026-10-26T00:00:00Z` | `2026-11-23T00:00:00Z` |
| 2. Run the study on all three sources | 56 days | `2026-09-28T00:00:00Z` | `2026-11-23T00:00:00Z` |

I use complete UTC weeks with a common end date, so the shorter cohort sits inside the longer one. I use `2026-11-30T00:00:00Z` as the **exclusive attempt-start cutoff**, one week after the cohort ends. I apply the same start cutoff to all three workflows. Runs created earlier have more follow-up time under this calendar cutoff.

The [pytest fixture](../../data/pilot/README.md) remains a regression control. I use the [TypeScript cache study](../experiments/typescript-go-build-cache-results.md) as a separate example of measuring a specific CI change.

## Eligibility and observation limits

1. I enumerate distinct Run IDs by repository, workflow ID, and original `created_at` inside the window. I accept all trigger event types. I record their mix where available so the scope can be reproduced and differences across workflows can be interpreted.
2. The current collector imports runs with status `completed` at retrieval. For the rates, I require attempt 1 to have started before the cutoff and to have a known terminal conclusion at retrieval. I verify the numbered attempt history and exclude runs whose cutoff eligibility or later outcomes are unresolved. I compare the completed subset with an independent, unfiltered enumeration of Run IDs. I report runs still open at retrieval, late first attempts, missing or inconsistent histories, and unresolved cutoff classifications in the coverage counts.
3. I accept attempts whose individual `run_started_at` is earlier than the cutoff. Attempts starting at or after the cutoff stay in the captured data for reconciliation. They contribute to the late-attempt count. I use the terminal conclusion of qualifying attempts as reported at retrieval. An included attempt can finish after the cutoff. This describes outcomes visible at retrieval for attempts started before the cutoff.
4. I record the retrieval start and end in UTC for each source and save the inputs or their reproducible reference, plus commands and coverage counts. Rebuilds and parity checks use the same captured inputs. A later API read can reveal additional or changed observations. Historical outcomes as of the cutoff require independently verified completion timestamps. I keep this limitation with the results.

I reconcile run, attempt, and job-listing keys. An API error or missing page is a collection gap. I resolve it or label the affected results as incomplete. I keep job-listing coverage separate from run and attempt coverage. [GitHub workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs) · [GitHub workflow jobs API](https://docs.github.com/en/rest/actions/workflow-jobs)

## Run-level rates

I count each eligible Run ID once per workflow.

| Count | Definition |
| --- | --- |
| Initially failed runs | First attempt concluded with `failure`. |
| Rerun initial failures | Initially failed runs with at least one later attempt starting before the cutoff. |
| Recovered runs | Initially failed runs with at least one later attempt starting before the cutoff that reports `success` at retrieval. |

| Rate | Numerator | Denominator |
| --- | --- | --- |
| Rerun rate after initial failure | Rerun initial failures | Initially failed runs |
| Recovery rate after initial failure | Recovered runs | Initially failed runs |
| Recovery among rerun initial failures | Recovered runs | Rerun initial failures |

An initially failed run without a qualifying rerun remains in the initially failed denominator. I report non-failure first-attempt conclusions separately, including `cancelled` and `action_required`. I show the counts with each rate and use SQL `NULL` for a zero denominator. I keep workflow results separate and identify small denominators before drawing conclusions.

## Job time and elapsed recovery

- For each qualifying rerun attempt, I classify each reported job row using its start time. A start before the attempt start is **carried forward**. A start at or after the attempt start is **started in the attempt**. A missing or unreliable start makes the classification **unknown**. I use attempt job listings and keep their original keys and timestamps for validation.
- I sum `completed_at - started_at` for jobs started in qualifying rerun attempts, with positive valid durations and terminal conclusions `success`, `failure`, `cancelled`, or `timed_out`. I include the eligible job duration for the whole attempt, including activity after the start cutoff. I publish the qualifying row count, exclusions, and timestamp coverage with the total. Parallel jobs contribute their durations separately, so the sum measures job execution time.
- I report elapsed time to recovery only if I verify end timestamps for both the first failed attempt and the first qualifying successful attempt. When the evidence supports it, I measure the time between those endpoints and show the result with its coverage. If the evidence is insufficient, I record the gap and leave the metric unavailable. An API `updated_at` value alone does not establish an attempt end.

## Gate for expansion

I validate the 28-day TypeScript cohort first. I reconcile Run IDs against the API, check all three rates and eligible job durations against independent SQL, and trace representative records back to the source. I include late reruns, incomplete histories, and carried-forward or skipped jobs in the validation cases. Once those checks pass, I use the same rules for all three workflows in the 56-day window and report their coverage and metrics separately.

The [28-day TypeScript cohort report](typescript-cohort-28d.md) records the inputs and results. The [Phase 1 validation](typescript-phase-1-validation.md) records the independent checks, source traces, and decision for the 56-day expansion. The expansion covers TypeScript, Guava, and Docker Compose. [56-day cohort report](three-workflow-rerun-cohort-56d.md)
