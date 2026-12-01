# TypeScript smoke build cache results

The [preregistered protocol](typescript-go-build-cache.md) fixes five TypeScript revisions, 20 pairs and a 10% minimum practical improvement.

## Result

In the public verification run on December 1, 2026, restoring the Go build cache reduced the elapsed time of the TypeScript compiler smoke sequence by **87.30%**. The 95% confidence interval was **86.99% to 87.61%**. The lower bound exceeds 10%, so the result meets the preregistered practical threshold.

| Measure | Result |
| --- | ---: |
| Valid pairs | 20 of 20 |
| Median sequence time, empty Go build cache | 237.3 s |
| Median sequence time, restored Go build cache | 32.2 s |
| Median cache archive extraction time, included in treatment | 3.6 s |

Each revision contributes the mean of its four paired relative reductions. The overall estimate weights the five commit means equally. The interval uses those five means and four degrees of freedom.

| TypeScript revision | Mean reduction |
| --- | ---: |
| [`399a95c9715b`](https://github.com/microsoft/TypeScript/commit/399a95c9715b0cdf77aa8a23cf9cf557d8585b41) | 87.26% |
| [`88071f4e84b1`](https://github.com/microsoft/TypeScript/commit/88071f4e84b1517c58429b4e10908275824c225c) | 86.93% |
| [`61cec26cecb2`](https://github.com/microsoft/TypeScript/commit/61cec26cecb219188dab509a8ea80560e83018a4) | 87.25% |
| [`8e8b07711ad3`](https://github.com/microsoft/TypeScript/commit/8e8b07711ad3896eac4b717239a20834363c34c5) | 87.58% |
| [`131c3d30c822`](https://github.com/microsoft/TypeScript/commit/131c3d30c822ae044cfb5cc2dfe4cdb15fc5d6a4) | 87.48% |

## Validity and scope

The [controlled baseline](https://github.com/DanR-ghub/ci-reliability-analytics/actions/runs/46614547032) and [paired experiment](https://github.com/DanR-ghub/ci-reliability-analytics/actions/runs/46614553369) used GitHub-hosted Ubuntu 24.04 on `x86_64` (image `20261122.23.1`), Node.js 24.22.1, npm 11.21.1, and Go 1.27.2. All 20 pairs passed on their first attempt. Both arms of every pair preserved race detection and produced equivalent outcomes and diagnostics for both compiler checks.

The estimate applies to a same-revision rerun of the compiler smoke sequence with a local cache archive hit. Cache service transfer, creation, upload, and misses remain outside the timed sequence. The five neighboring revisions bound the scope of the result.

## Evidence and reproduction

The [pair ledger](../../data/experiments/typescript-cache/pairs.json) records each attempt's job URL, revision, order, runner image, lock hashes, compiler outcomes, cache archive digest, and wall times. The linked workflow run retains the command logs. Run the analysis from the repository root.

```sh
python scripts/analyze-typescript-cache.py data/experiments/typescript-cache/pairs.json --output summary.json
```

The workflow's analysis and a local rerun on the committed ledger returned identical results.
