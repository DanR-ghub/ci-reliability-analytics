# TypeScript smoke build cache results

The [preregistered protocol](typescript-go-build-cache.md) fixes five TypeScript revisions and 20 pairs.

The [controlled baseline](https://github.com/DanR-ghub/ci-reliability-analytics/actions/runs/46445286942) passed on November 30, 2026 with runner image `ubuntu24 20261122.23.1`, Node.js 24.22.1, npm 11.21.1, and Go 1.27.2. The race-enabled build and both compiler checks passed with cold caches. This run qualifies the smoke sequence for the experiment.

## Reproduce the analysis

The [experiment workflow](../../.github/workflows/typescript-cache-experiment.yml) archives one JSON record per pair attempt and the command logs. Download the pair artifacts from a single workflow run and unpack them under one directory. Run the analysis from the repository root.

```sh
python scripts/analyze-typescript-cache.py path/to/pairs --output summary.json
```

The summary records the sample size and any unresolved pairs. A complete, equivalent sample also reports five commit means, the overall reduction, the 95% interval, and the decision against the 10% threshold.
