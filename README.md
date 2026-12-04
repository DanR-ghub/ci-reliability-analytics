# CI Reliability Analytics

CI Reliability Analytics tracks failures and recovery in GitHub Actions. It answers which workflows fail, how often a rerun restores a passing build, and whether a targeted change improves CI.

## Rerun study

How often does a rerun turn a failed CI run green, and what does it cost? I measured it in ten open-source projects, including VS Code (Microsoft), PyTorch (Meta), and Angular (Google). The Power BI report compares them and links every result to its runs on GitHub.

- [Study results](docs/analysis/rerun-study-results.md)
- [How I chose, collected, and checked the data](rerun_study/README.md)
- [Download the Power BI report](powerbi/RerunStudy.pbix)
- [Report pages and methodology](docs/power-bi-kpi.md)

## Pilot

The pilot uses selected public workflows from Microsoft TypeScript, Google Guava, and Docker Compose. The first metric is the share of initially failed runs that succeed on a later attempt. The selected cases validate the calculation.

- [Pilot findings](docs/pilot/workflow-linkage.md)
- [Report usage and reproducibility](docs/releases/v0.1.0.md)
- [Product roadmap](docs/roadmap.md)

## Project use

You can read the published findings and use any demo made available through its public interface. Reuse of original project materials requires prior written permission as described in the [rights notice](LICENSE). Contact the [project owner](https://github.com/DanR-ghub) to request permission or discuss a collaboration.
