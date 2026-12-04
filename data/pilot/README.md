# Pilot fixtures

The fixtures describe completed workflow runs, their attempts, and their job listings. The three portfolio sources are Microsoft TypeScript, Google Guava, and Docker Compose. Each portfolio fixture contains one observed failure-to-success case with complete attempt listings. These cases are selected examples for testing the pipeline. The source survey records earlier candidates, including Black and tox.

`observed.json` is a pytest control fixture for offline regression testing. `synthetic.json` covers recovery, a persistent failure, a cancellation, a rerun of an initially successful run, and a job row with missing timestamps.

## Provenance and scope

The portfolio fixtures were retrieved on November 28, 2026. Each job listing was paged separately with `per_page=25`. The retrieved row counts matched the API total for each attempt.

| Fixture | Source | Workflow | Observed run | API job rows per attempt |
| --- | --- | --- | --- | ---: |
| `typescript.json` | `microsoft/TypeScript` | `.github/workflows/ci.yml` | [45299141445](https://github.com/microsoft/TypeScript/actions/runs/45299141445) | 29 |
| `guava.json` | `google/guava` | `.github/workflows/ci.yml` | [45266696694](https://github.com/google/guava/actions/runs/45266696694) | 11 |
| `docker-compose.json` | `docker/compose` | `.github/workflows/ci.yml` | [45774420263](https://github.com/docker/compose/actions/runs/45774420263) | 57 |

The pytest control fixture uses the following source details:

- Repository: `pytest-dev/pytest`
- Workflow: `.github/workflows/test.yml`
- Cohort window: November 1–26, 2026 (UTC)
- Retrieval date: November 27, 2026
- Source: [run 45890405054](https://github.com/pytest-dev/pytest/actions/runs/45890405054), [attempt 1](https://api.github.com/repos/pytest-dev/pytest/actions/runs/45890405054/attempts/1), and [attempt 2](https://api.github.com/repos/pytest-dev/pytest/actions/runs/45890405054/attempts/2)
- Job collection: `/actions/runs/45890405054/attempts/{attempt}/jobs?per_page=20&page={1,2}` for each attempt. Both responses reported 32 total jobs per attempt, recovered across two pages.

Only technical identifiers, status, conclusions, and timestamps are retained. The fixture excludes account identifiers, PR numbers and descriptions, run names, branch names, logs, and runner details.

| Entity | Grain within a source | Fields used |
| --- | --- | --- |
| Run | `run_id` | Source revision (null for synthetic inputs), UTC creation time, latest attempt number |
| Attempt | `run_id, run_attempt` | Terminal status, conclusion, UTC start time |
| Job listing row | `run_id, run_attempt, job_id` | Terminal status, conclusion, UTC start and completion (nullable). The attempt identifies the queried API listing. |

For each rerun, compare the job start with the attempt start. Classify early starts as carried forward, starts at or after the attempt start as started during that attempt, and missing starts as unknown. Treat this as a timestamp classification. Check the job conclusion and duration before attributing executed work or cost.

The source returned three skipped job rows whose completion timestamp predates their start. Guava has one and Docker Compose has two. Preserve the timestamps in the fixture and count these rows as invalid durations. Exclude invalid durations from latency and compute-time metrics.

## Expected results

Rerun recovery rate uses initially failed runs as its denominator and counts a run in the numerator when a later attempt succeeds. An initially failed run without a rerun stays in the denominator. Cancelled or initially successful runs stay outside it. This is a fixture-level check. The [local pipeline guide](../../docs/local-pipeline.md#recovery-after-initial-failure) defines the metric.

| Fixture | Runs | Attempts | Job rows | Initially failed | Recovered | Rerun rows carried forward | Rerun rows started in attempt | Unknown rerun start |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TypeScript | 1 | 2 | 58 | 1 | 1 | 27 | 2 | 0 |
| Guava | 1 | 2 | 22 | 1 | 1 | 1 | 10 | 0 |
| Docker Compose | 1 | 2 | 114 | 1 | 1 | 53 | 4 | 0 |
| pytest control | 1 | 2 | 64 | 1 | 1 | 30 | 2 | 0 |
| Synthetic | 4 | 6 | 7 | 2 | 1 | 0 | 2 | 1 |

Run the offline checks from the repository root:

```console
python -m unittest discover -s tests -p test_pilot_fixtures.py -v
```
