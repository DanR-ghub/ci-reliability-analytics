# Workflow selection and PR linkage

These are my notes from the pilot in November 2026, before I chose the ten projects of the [rerun study](../analysis/rerun-study-results.md). I wanted to know which workflows have enough runs, and how often GitHub links a run to its pull request (PR).

## Sampling

I queried the [repository workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-repository) with `event=pull_request`, `status=completed`, `created=2026-11-01..2026-11-26`, `per_page=50`, and `page=1..5`. I collected the snapshot on November 27, 2026. I read at most 250 rows per repository, checked that no run ID appeared twice, and counted the workflow paths in this sample. The rows are the most recent runs of the window, so the counts describe the sample and not the whole month.

I counted a run as directly linked if it had exactly one PR reference whose base repository ID matched the repository ID of the run. The share is out of every completed run of the workflow in the sample, including cancelled or skipped runs, so it shows how often GitHub gives the link. A rerun is a run whose latest `run_attempt` is greater than one.

For each workflow, I took the first ten different head SHAs without a direct PR reference, in the order of the API, and queried the [pull requests associated with each commit](https://docs.github.com/en/rest/commits/commits#list-pull-requests-associated-with-a-commit). I accepted a result only if both the base repository and the head SHA of the PR matched. A full page of results would have stayed unresolved until I had read the next pages. This test is separate from the share of direct links.

## Results

| Repository | Workflow | Repository API total | Repository rows read | Workflow rows | Direct PR links | Reruns | Cancelled or skipped | Exact SHA links in diagnostic sample |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `pytest-dev/pytest` | `.github/workflows/test.yml` | 314 | 250 | 250 | 28 (11.2%) | 7 | 63 | 0/10 |
| `pypa/packaging` | `.github/workflows/test.yml` | 1356 | 250 | 51 | 25 (49.0%) | 1 | 13 | 0/10 |
| `pypa/pip` | `.github/workflows/ci.yml` | 199 | 199 | 88 | 0 (0.0%) | 2 | 18 | 0/10 |

All 30 commit lookups returned empty lists. This does not show what the lookup would find for the other runs. A PR can also have moved on to a newer commit, so matching the exact head SHA can miss valid links.

The [expanded source survey](source-survey.md) added `dlt-hub/dlt` as a fourth project that I checked in depth, with the same filters and page limits. The API reported 155 runs, and I read all 155. All of them use `.github/workflows/main.yml`. There were 64 direct PR links (41.3%), 40 reruns, and 25 cancelled or skipped runs. I used only the direct links here. The 30 exact SHA lookups cover the three workflows in the table.

## Decision

I chose the public CI of `microsoft/TypeScript` as the lead case for the analysis of runs and attempts. With the same filters, the first eight repository pages gave 400 different runs. Of these, 200 used `.github/workflows/ci.yml` (workflow ID 73). Of those 200, 64 had direct PR links (32%), and 18 had more than one attempt. I read the first attempt of all 18 reruns. Two were `failure → success`, eleven were `action_required → success`, four were `action_required → failure`, and one was `cancelled → success`. I counted these as separate categories. I did the exact SHA lookups only for the three workflows in the table.

I kept `pytest-dev/pytest` and `.github/workflows/test.yml` as the reference for the offline fixtures. Its sample has 250 runs and a confirmed [failure followed by a successful rerun](https://github.com/pytest-dev/pytest/actions/runs/45890405054). I kept `dlt-hub/dlt` as the comparison from the data tools, and packaging and pip for testing the method.

I chose the public CI of `google/guava` and `docker/compose` as the comparisons. The Guava workflow has 126 runs in the sample, 16 direct PR links (12.7%), and one rerun. For Docker Compose, I read November 1–15 and November 16–26 separately to stay below the limit of the API, and then checked that no run appeared twice among all 1,432 runs of the repository. Workflow ID 12764968 has 293 runs, three direct PR links (1.0%), and 38 reruns. Its [confirmed failure and recovery](https://github.com/docker/compose/actions/runs/45774420263) has complete job pages for both attempts. The counts for Docker Compose and Guava use the direct PR links.

I had planned a study at the level of PRs. It needed three workflows with about 200 runs each and reliable links for 80% of them. None of the workflows I checked met both targets, so I left claims about PRs out of v0.1 and gave every result as a share of runs.

For the time a run takes, I decided to show the median and the number of runs first. Before publishing a 95th percentile, I wanted to define which outcomes and timestamps count, and to check how many runs were left after filtering. The sample of 250 runs looked large enough to try that for a whole workflow. For smaller groups, such as reruns, I planned to show only counts and medians until there were enough runs. I also decided not to use `updated_at` as the time a run ended.
