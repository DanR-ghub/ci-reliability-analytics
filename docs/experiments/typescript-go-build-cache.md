# TypeScript smoke build cache experiment

Protocol recorded on 2026-11-30 before paired measurements. [Issue #10](https://github.com/DanR-ghub/ci-reliability-analytics/issues/10) tracks the protocol and [issue #11](https://github.com/DanR-ghub/ci-reliability-analytics/issues/11) tracks execution and analysis.

## Hypothesis

Restoring an exact-revision Go build cache on a TypeScript CI rerun will reduce the elapsed time of the compiler smoke sequence while preserving race detection and both compiler checks. The [pinned pilot run](https://github.com/microsoft/TypeScript/actions/runs/45299141445) spent 228 of its 286 seconds in the race-enabled build. That single observation motivates the change. The prediction is a **20% reduction** in the timed sequence, with **10%** as the minimum practical improvement.

The upstream job already restores [Go modules](https://github.com/microsoft/TypeScript/blob/399a95c9715b0cdf77aa8a23cf9cf557d8585b41/.github/actions/setup-go/action.yml). This experiment changes the state of [`GOCACHE`](https://pkg.go.dev/cmd/go#hdr-Build_and_test_caching), which holds compiled Go outputs. It estimates a cache hit on a rerun of the same revision by restoring a local archive. Cache service transfer, cache creation and upload, miss rates, and broader CI impact require separate evidence.

## Baseline and treatment

Before collecting pairs, record a successful [controlled baseline](../pilot/pinned-workflow.md#controlled-typescript-smoke-baseline) from issue #3 with the runner image, tool versions, and outcomes of the race-enabled build and both compiler checks. Use GitHub-hosted Ubuntu 24.04, Node.js 24.22.1, npm 11.21.1, and Go 1.27.2 for both arms of each pair. Use one fresh runner job per pair, with the two arms running sequentially on that runner.

| Arm | Go build cache at the start of the timed sequence |
| --- | --- |
| A (baseline) | Empty `GOCACHE` directory |
| B (treatment) | Empty `GOCACHE` directory, then extract the locally prepared cache archive inside the timer |

Prime once per pair in the same job by running the complete smoke sequence on the exact upstream revision. Save only the Go build cache in an archive for B. Snapshot the npm and Go module caches from this preparation and restore fresh copies to both arms outside the timer. Before each arm, start from a clean checkout at the same absolute path with the same environment, empty build output, and a new Go build cache directory at the same absolute path. Preserve the lockfile and use the same compiler and system libraries throughout the job. Use no build outputs from priming or from the other arm except the Go cache restored for B.

Run the same commands in both arms as in the [baseline script](../../scripts/run-typescript-smoke.py).

```sh
npm ci
./node_modules/.bin/hereby build --race
./built/local/tsc -p ./tsc/testdata/fixtures/compiler --noEmit --singleThreaded
./built/local/tsc -p ./tsc/testdata/fixtures/compiler --noEmit
```

## Revisions and run order

The sample is the pinned pilot revision and its four first-parent predecessors. Schedule four independent runner jobs per revision, one per order entry, for **20 pairs across five commits**.

| Revision (`microsoft/TypeScript`) | Pair 1 | Pair 2 | Pair 3 | Pair 4 |
| --- | --- | --- | --- | --- |
| `399a95c9715b0cdf77aa8a23cf9cf557d8585b41` | AB | BA | BA | AB |
| `88071f4e84b1517c58429b4e10908275824c225c` | BA | AB | AB | BA |
| `61cec26cecb219188dab509a8ea80560e83018a4` | AB | BA | BA | AB |
| `8e8b07711ad3896eac4b717239a20834363c34c5` | BA | AB | AB | BA |
| `131c3d30c822ae044cfb5cc2dfe4cdb15fc5d6a4` | AB | BA | BA | AB |

Four pairs per commit balance which arm runs first and provide repeated timings on fresh runners. Five commits make it possible to estimate between-commit variation within a small runner budget. These neighboring revisions cover a narrow slice of the codebase. The sample is a fixed precision and budget choice for an exploratory study.

## Measurement and decision

Use monotonic elapsed wall time in milliseconds. Start before archive extraction for B or directly before `npm ci` for A. Stop when the default compiler check exits. Include all four commands and treatment extraction in the primary metric. Record individual phase times for diagnosis.

For a valid pair, compute the relative reduction as `100 * (A_ms - B_ms) / A_ms`. Average the four reductions within each commit, then average the five commit means with equal weight. Report the five commit means, the overall estimate, and a two-sided 95% t interval using the sample standard deviation of the five commit means divided by the square root of five, with four degrees of freedom. Interpret the interval for this controlled sample given its small size and neighboring revisions.

| Outcome | Rule for a complete, equivalent sample |
| --- | --- |
| Meets the practical threshold | Lower interval bound is greater than 10% |
| Falls below the practical threshold | Upper interval bound is less than 10% |
| Inconclusive | The interval contains 10%, including either endpoint |

A treatment-only build or check failure blocks a favorable conclusion. Record it as a validation failure and investigate before proposing the change.

## Validity, exclusions, and stopping

- Confirm that each arm ran all four commands successfully from the stated revision, used the same lockfile and toolchain, and compiled a fresh executable with race detection enabled. Capture the compiler version and compare the exit codes and diagnostics from the two fixture checks for equivalence.
- Record pair ID, attempt number, revision, order, job URL, runner image and architecture, toolchain versions, dependency lock hashes, `GOCACHE` state and archive digest, command exit codes, compiler check diagnostics, stage timings, and total elapsed milliseconds. List every failed or excluded attempt with its reason.
- Discard the full pair for a runner outage, failed checkout, instrumentation failure, or environment or cache-state mismatch. Allow one retry of that pair on a fresh runner for these setup or infrastructure failures, preserving its revision and order. Record build or compiler check failures separately as validation failures and keep their logs.
- Keep every valid pair, including slow runs. Stop after the 20 planned pairs and their allowed retries. Publish the run ledger and label the timing conclusion inconclusive if any pair remains missing or fails equivalence. Record protocol deviations before interpreting the data.
