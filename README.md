# CI Reliability Analytics

CI Reliability Analytics tracks failures and recovery in GitHub Actions. It answers which workflows fail, how often a rerun restores a passing build, and whether a targeted change improves CI.

## Pilot

The pilot uses selected public workflows from Microsoft TypeScript, Google Guava, and Docker Compose. The first metric is the share of initially failed runs that succeed on a later attempt. The selected cases validate the calculation. Comparing recovery rates across repositories will require a defined time window and all qualifying runs.

- [Pilot findings](docs/pilot/workflow-linkage.md)
- [Download the Power BI preview](powerbi/PilotRecovery-preview.pbix)
- [Report usage and reproducibility](docs/releases/v0.1.0.md)
- [Product roadmap](docs/roadmap.md)

## Project use

You can read the published findings and use any demo made available through its public interface. Reuse of original project materials requires prior written permission as described in the [rights notice](LICENSE). Contact the [project owner](https://github.com/DanR-ghub) to request permission or discuss a collaboration.
