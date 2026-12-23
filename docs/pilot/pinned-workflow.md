# Pinned workflow and replay

## TypeScript case

| Item | Value |
| --- | --- |
| Repository | `microsoft/TypeScript` |
| Workflow | [`.github/workflows/ci.yml` at the run head](https://github.com/microsoft/TypeScript/blob/399a95c9715b0cdf77aa8a23cf9cf557d8585b41/.github/workflows/ci.yml) |
| Run head SHA | `399a95c9715b0cdf77aa8a23cf9cf557d8585b41` |
| Public evidence | [Run 45299141445](https://github.com/microsoft/TypeScript/actions/runs/45299141445) |
| Attempt 1 | `failure`, started at `2026-11-24T00:40:59Z` |
| Attempt 2 | `success`, started at `2026-11-24T16:07:29Z` |

The attempt jobs API returned 29 entries per attempt. In attempt 2, 27 entries have start times before that attempt's start. `codegen` and `required` are the two jobs that started during the second attempt. For example, `smoke` appears under both attempts with different job IDs and identical start and end times. So I kept the list of jobs as the API returns it, and used the times of the jobs and the attempts to count only the work that started during a rerun. A missing time counts as unknown.

The public `smoke` job ran in the GitHub Actions runner group. It took 286 seconds, from `2026-11-24T00:41:04Z` to `2026-11-24T00:45:50Z`. The build step took 228 seconds, while the two compiler checks took 17 and 2 seconds. These times describe a single run. The race-enabled build took most of the time, so I tested [restoring its Go build cache](../experiments/typescript-go-build-cache-results.md).

### Controlled TypeScript smoke baseline

I repeated the steps of the `smoke` job at this revision in the workflow [TypeScript smoke baseline](../../.github/workflows/typescript-smoke-baseline.yml). It uses Ubuntu 24.04, Node.js 24.22.1, npm 11.21.1, Go 1.27.2, and the lockfile of the project. It records the exact revision, the machine image, the versions of the tools, and the time of each step. The baseline does not restore any cache. The rest of the TypeScript CI has more tests, the context of a PR, a Microsoft runner, and coverage reports, so the result applies to the `smoke` job only.

To run it on your own Linux machine, install the same versions of the tools, Python 3, and a C compiler for the Go build with race detection. Check out the revision above and run this from the root of this repository:

```console
python3 scripts/run-typescript-smoke.py /path/to/pinned-typescript-checkout
```

A successful [controlled baseline run](https://github.com/DanR-ghub/ci-reliability-analytics/actions/runs/46614547032) on December 1, 2026 confirmed that this revision runs in my repository. The GitHub-hosted runner logged `ubuntu24 20261122.23.1` on Linux `x86_64`. Node.js 24.22.1, npm 11.21.1, and Go 1.27.2 passed the version checks. The run started with empty Go build, Go module, and npm caches.

| Command | Outcome | Elapsed (seconds) |
| --- | --- | ---: |
| Install locked npm dependencies | Passed | 7.565 |
| Build the compiler with race detection | Passed | 284.419 |
| Check the fixture in single-threaded mode | Passed | 20.455 |
| Check the fixture with default settings | Passed | 2.325 |

GitHub Actions checks the baseline when its workflow or runner script changes in a pull request. To reproduce it on demand, select **Run workflow** in Actions. The baseline confirms the four commands run under the controlled settings. The [paired experiment protocol](../experiments/typescript-go-build-cache.md) defines how to measure the effect of restoring a Go build cache.

## pytest fixture provenance

| Item | Value |
| --- | --- |
| Repository | `pytest-dev/pytest` |
| Workflow | [`.github/workflows/test.yml` at the run head](https://github.com/pytest-dev/pytest/blob/d6e7262ea3ea0b44f99b3b92258a1d8efc9bcc2a/.github/workflows/test.yml) |
| Run head SHA | `d6e7262ea3ea0b44f99b3b92258a1d8efc9bcc2a` |
| Evidence | [Run 45890405054](https://github.com/pytest-dev/pytest/actions/runs/45890405054) |
| Attempt 1 | `failure`, started at `2026-11-26T20:21:07Z`, 32 jobs |
| Attempt 2 | `success`, started at `2026-11-26T20:35:32Z`, 32 jobs |

Both attempts have the same head SHA. The workflow builds the package, runs a matrix of tests, and uses external actions and dependencies. A pull request started the run. Starting it by hand at the same commit would not guarantee the same checkout, machine image, or caches. The data of the two attempts shows that the run went from failure to success. I did not run the tests of pytest again myself.

## Offline data replay

The replay loads the saved runs, attempts, and jobs and calculates the recovery again without the network. It does not run the tests of pytest. It checks the data and the calculation, and says nothing about how long the original workflow took or why the first attempt failed.

The replay uses the [pilot fixtures](../../data/pilot/README.md). Run the following command from the repository root:

```console
python -m unittest discover -s tests -p test_pilot_fixtures.py -v
```

The tests need Python 3.12 and no GitHub token. The [Data checks workflow](../../.github/workflows/local-pipeline.yml) runs them too. The fixture comes from the pytest run above.
