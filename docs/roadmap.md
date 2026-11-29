# Roadmap

| Milestone | Work | Exit criteria |
| --- | --- | --- |
| Data Source Pilot | [#1](https://github.com/DanR-ghub/ci-reliability-analytics/issues/1)–[#4](https://github.com/DanR-ghub/ci-reliability-analytics/issues/4) | Compare public sources, validate linkage and coverage, reproduce one pinned workflow or document a controlled alternative, and prepare a publishable sample with deterministic fixtures. |
| v0.1 — Reproducible Local Pipeline | [#5](https://github.com/DanR-ghub/ci-reliability-analytics/issues/5), [#6](https://github.com/DanR-ghub/ci-reliability-analytics/issues/6), [#8](https://github.com/DanR-ghub/ci-reliability-analytics/issues/8), [#9](https://github.com/DanR-ghub/ci-reliability-analytics/issues/9) | Reproduce results from a clean checkout without GitHub credentials or Fabric. CI verifies the local pipeline. Recovery agrees with a full rebuild. SQL and DAX agree on selected cuts and the Import report opens offline. |
| v0.2 — CI Optimization Experiment | [#10](https://github.com/DanR-ghub/ci-reliability-analytics/issues/10), [#11](https://github.com/DanR-ghub/ci-reliability-analytics/issues/11) | Lock the metric, predicted effect, and decision rule before measurement. Report the paired estimate, uncertainty, and limitations for the selected workflow. |

After the experiment, evaluate Fabric access and cost before opening deployment work. A deployment milestone requires an available workspace and an end-to-end path with matching local and Fabric results.

## Repository setup

[#7](https://github.com/DanR-ghub/ci-reliability-analytics/issues/7) tracks the contribution workflow and this roadmap. Create the first two milestones in GitHub without due dates and assign the linked issues. Add the `data`, `pipeline`, and `power-bi` labels and enable the `main` ruleset described in the [contribution guide](../CONTRIBUTING.md) when repository settings are available. Open the experiment milestone after reviewing the pilot decision.
