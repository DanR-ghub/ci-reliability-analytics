# Pilot source survey

## Scope and method

These are my notes from the pilot in November 2026, before I chose the ten projects of the [rerun study](../analysis/rerun-study-results.md). I screened 20 public repositories that use GitHub Actions. The first eight cover general Python projects, test tools, packaging, and the CI of the Python interpreter. The other twelve are eight data tools and four projects with different tests or workflows. I picked them by hand to choose a source of data, so they are not a random sample.

On November 27, 2026 UTC, I queried the [repository workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-repository) with `event=pull_request`, `status=completed`, `created=2026-10-01..2026-11-26`, and `per_page=15`. The dates are when the runs were created, in UTC. I kept every row, including cancelled and skipped runs. The first page shows only the most recent runs of a repository, and several first pages cover only one day.

I recorded the `total_count` of the API separately from what I counted in the sample. GitHub returns at most 1,000 results per filtered search, so I read totals above that limit only as a sign of how busy a repository is. To list all of those runs, I would have needed shorter windows and a check for duplicates by repository and run ID. The counts are from the time of the query. Runs that GitHub deletes and later reruns can change them.

I used the first page to look at the fields, the number of workflows, the reruns, and the links to pull requests (PRs). Fifteen rows are too few to say how long the slowest runs take, how often reruns help, or why PR links are missing. For the projects I checked in depth, I set myself these rules: use workflow IDs or paths that do not change, cover more than one day, check that the attempts and jobs are complete, and aim for about 200 runs per workflow. I also wanted to show the number of runs behind every measure, and to check the links separately before using any measure of PRs.

For each repository, I queried `/actions/runs/{run_id}/attempts/1/jobs?per_page=1` for the first run in the sample with `run_attempt > 1`, or for the first run if there was no rerun, and recorded the number of jobs. A zero means that GitHub returned no jobs for that attempt. A successful query shows only that the jobs of that attempt can be read.

## Results

### Initial screening

| Repository | Reported API total | Sampled runs | Sample creation span (UTC) | Workflow paths | Sampled reruns | Sampled runs with PR metadata | Reported jobs in probed first attempt |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| `psf/requests` | 30 | 15 | 2026-11-02 – 2026-11-02 | 5 | 0 | 10 | [0](https://github.com/psf/requests/actions/runs/41505615242) |
| `pallets/flask` | 5 | 5 | 2026-10-07 – 2026-10-30 | 3 | 0 | 0 | [1](https://github.com/pallets/flask/actions/runs/41077327237) |
| `psf/black` | 2500 | 15 | 2026-11-26 – 2026-11-26 | 6 | 0 | 0 | [0](https://github.com/psf/black/actions/runs/45891413930) |
| `pypa/packaging` | 1963 | 15 | 2026-11-26 – 2026-11-26 | 5 | 0 | 0 | [1](https://github.com/pypa/packaging/actions/runs/45911786628) |
| `pytest-dev/pytest` | 818 | 15 | 2026-11-26 – 2026-11-26 | 1 | 2 | 3 | [32](https://github.com/pytest-dev/pytest/actions/runs/45890405054) |
| `python/cpython` | 2500 | 15 | 2026-11-26 – 2026-11-26 | 3 | 0 | 0 | [2](https://github.com/python/cpython/actions/runs/45910888694) |
| `tox-dev/tox` | 2500 | 15 | 2026-11-26 – 2026-11-26 | 3 | 0 | 0 | [0](https://github.com/tox-dev/tox/actions/runs/45820960669) |
| `pypa/pip` | 590 | 15 | 2026-11-25 – 2026-11-26 | 2 | 0 | 0 | [38](https://github.com/pypa/pip/actions/runs/45913928914) |

### Expanded screening

A direct PR link in this table means one PR reference that matches the base repository of the run. It comes from the first page only, so it is a first impression.

| Repository | Reason for inclusion | Reported API total | Sampled runs | Sample creation span (UTC) | Workflow paths | Sampled reruns | Direct PR links | Reported jobs in probed first attempt |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| `dbt-labs/dbt` | Transformation tooling | 2500 | 15 | 2026-11-26 – 2026-11-26 | 6 | 0 | 6 | [1](https://github.com/dbt-labs/dbt/actions/runs/45914100890) |
| `duckdb/duckdb` | Analytical database | 2500 | 15 | 2026-11-26 – 2026-11-26 | 1 | 1 | 0 | [0](https://github.com/duckdb/duckdb/actions/runs/45890354426) |
| `apache/airflow` | Orchestration and matrix CI | 2500 | 15 | 2026-11-26 – 2026-11-26 | 2 | 3 | 0 | [0](https://github.com/apache/airflow/actions/runs/45910197366) |
| `pandas-dev/pandas` | Data library with platform matrices | 2500 | 15 | 2026-11-26 – 2026-11-26 | 6 | 0 | 0 | [2](https://github.com/pandas-dev/pandas/actions/runs/45912897337) |
| `pola-rs/polars` | Mixed Python and Rust checks | 2500 | 15 | 2026-11-26 – 2026-11-26 | 9 | 0 | 0 | [1](https://github.com/pola-rs/polars/actions/runs/45902743346) |
| `ibis-project/ibis` | Backend compatibility checks | 2500 | 15 | 2026-11-26 – 2026-11-26 | 7 | 0 | 0 | [0](https://github.com/ibis-project/ibis/actions/runs/45853472477) |
| `dlt-hub/dlt` | Ingestion and integration tests | 415 | 15 | 2026-11-24 – 2026-11-26 | 1 | 2 | 7 | [93](https://github.com/dlt-hub/dlt/actions/runs/45702309865) |
| `apache/superset` | BI application with integration tests | 2500 | 15 | 2026-11-26 – 2026-11-26 | 15 | 0 | 0 | [10](https://github.com/apache/superset/actions/runs/45909906541) |
| `astral-sh/ruff` | Mixed Rust and Python lint and test workflows | 2500 | 15 | 2026-11-26 – 2026-11-26 | 5 | 1 | 5 | [50](https://github.com/astral-sh/ruff/actions/runs/45896517219) |
| `fastapi/fastapi` | Service framework and compatibility CI | 2475 | 15 | 2026-11-24 – 2026-11-26 | 6 | 0 | 9 | [1](https://github.com/fastapi/fastapi/actions/runs/45784310332) |
| `encode/httpx` | Focused HTTP library test surface | 63 | 15 | 2026-11-24 – 2026-11-26 | 1 | 0 | 0 | [5](https://github.com/encode/httpx/actions/runs/45889602602) |
| `pypa/hatch` | Packaging workflows and Python compatibility | 564 | 15 | 2026-11-25 – 2026-11-26 | 5 | 0 | 0 | [20](https://github.com/pypa/hatch/actions/runs/45767742619) |

## Recognisable open-source case studies

After the 20 repositories, I checked more public projects that many readers know. I used the same filters for completed PR runs, from November 1 to 26, 2026 UTC, read 50 rows per page, and picked the workflow by its path. This time I looked for workflows that run the tests and for one that I could use in a controlled experiment.

| Public project | Target workflow | Repository rows read | Distinct workflow runs | Observed creation dates (UTC) | Direct PR links | Reruns |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| `microsoft/TypeScript` | `ci.yml` | 400 | 200 | 2026-11-20 to 2026-11-26 | 64 | 18 |
| `google/guava` | `ci.yml` | 250 | 126 | 2026-11-09 to 2026-11-26 | 16 | 1 |
| `docker/compose` | `ci.yml` | 1,432 | 293 | 2026-11-01 to 2026-11-26 | 3 | 38 |
| `google/googletest` | `ci.yml` | 128 | 59 | 2026-11-06 to 2026-11-26 | 6 | 0 |
| `vercel/next.js` | `build_and_test.yml` | 250 | 104 | 2026-11-26 | 30 | 2 |

TypeScript became the first choice. All 200 selected runs share workflow ID 73. I read the first attempt of every rerun, and two runs changed from `failure` to `success`. The [pinned example](https://github.com/microsoft/TypeScript/actions/runs/45299141445) has 29 distinct jobs on each of two attempts. Its [workflow definition](https://github.com/microsoft/TypeScript/blob/399a95c9715b0cdf77aa8a23cf9cf557d8585b41/.github/workflows/ci.yml) uses a matrix and local actions. At that point, I had not yet tried to run it on a fork or in a controlled test. The [controlled baseline](pinned-workflow.md#controlled-typescript-smoke-baseline) came later.

Guava became a comparison. Its [example](https://github.com/google/guava/actions/runs/45266696694) moved from failure to success, and both attempts report 11 jobs. The workflow uses secrets, so I would have had to check whether a job runs without them before repeating it. The [Next.js example](https://github.com/vercel/next.js/actions/runs/45889453579) reported 109 jobs in each attempt I checked, but its sample covers one day, so I kept it in reserve.

VS Code and GitHub Docs returned mixed workflow paths in their first 30 rows. React's canonical repository `react/react` returned six workflow paths in its first 50 rows. The query for the runs of ONNX Runtime returned HTTP 404. For the pilot, I left it at this first look. VS Code later became one of the ten projects of the rerun study.

### Container tooling case

For a third case, I checked Docker Compose, AWS CDK, AWS SDK for JavaScript, Netflix DGS, Next.js, and React. Docker Compose adds a container tool next to a compiler and a Java library. In the first checks, I found 40 PR build runs in 300 AWS CDK rows, 50 PR build runs in 200 AWS SDK rows, and 43 CI runs in the 86 Netflix DGS rows for the window. The sample of Next.js still covered one day, and the first page of React had six workflow paths.

For Docker Compose, I split the dates into November 1–15 and November 16–26 UTC. The 29 pages returned all 840 and 592 runs that the API reported, and no run ID appeared twice. Workflow ID 12764968 accounts for 175 and 118 of them. I compared five successful reruns with their first attempts. Three went from `failure` to `success`, and the other two began with `action_required`. These are examples, not an estimate of how often reruns help. The [pinned example](https://github.com/docker/compose/actions/runs/45774420263) has 57 distinct jobs in each attempt at the [same workflow revision](https://github.com/docker/compose/blob/f013c10e3eec04e0e8c39d9a36587e9b58acf0ed/.github/workflows/ci.yml).

## Decision

- I chose `microsoft/TypeScript` as the lead case. I planned to describe its test workflow first, and to choose an experiment only after I had a baseline that I could repeat with the same tests.
- I chose `google/guava` and `docker/compose` as the two comparisons. I planned to compare the outcomes and the number of reruns within each workflow, and to give the dates and the size of each sample.
- I kept `pytest-dev/pytest` as the reference for the offline fixtures. The larger query for November found 250 different runs of the same test workflow, and one run that went from failure to success has complete job pages for both attempts.
- I kept `dlt-hub/dlt` as the best comparison among the data tools. From November 1 to 26 UTC, five pages of 50 rows returned 155 different runs of `.github/workflows/main.yml`. Of those, 40 had reruns and 64 had direct PR links (41.3%). The [example failure-to-success run](https://github.com/dlt-hub/dlt/actions/runs/45702309865) returned 93 jobs in its first attempt. Its workflow uses secrets, so I would have had to check which jobs run without them before repeating any. The filters were the same as in the first check.
- I used `pypa/packaging` and `pypa/pip` to test the method. `duckdb/duckdb`, `apache/airflow`, `astral-sh/ruff`, and `fastapi/fastapi` were my reserve, in case I needed another full comparison. For them, I would first have had to query single workflows and check more jobs.
- I left the other projects out of the first release. Some have few runs. In others, I would have needed shorter windows, or a way to tell test jobs from jobs that add labels, publish, or build documentation.

The projects were enough for work on runs and attempts. Only 32% of the TypeScript runs in the sample had a direct PR link, so I kept measures of PRs out of the first release.

## Validation sequence

I planned the next checks in this order:

1. Read pages of 50 recent runs for each project on the short list, over the same days of November, and go deeper only where a workflow looked promising. Use shorter windows where the API limit would cut the list. Record the number of runs, the share with a direct PR link, and the reruns.
2. Look up the PR by the exact commit for a small sample of runs without a direct link, and keep the cases without a clear answer visible.
3. Read both attempts and every available job of one run that went from failure to success. Find the exact version of its workflow and a way to repeat it under control.
4. Keep only public technical IDs and times in a small sample, and add made-up cases with known results.

[Workflow selection and PR linkage](workflow-linkage.md) has the results of the first two, and [Pinned workflow and replay](pinned-workflow.md) of the third. The [pilot fixtures](../../data/pilot/README.md) are the fourth.
