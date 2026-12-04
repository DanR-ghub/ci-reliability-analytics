# Product roadmap

| Stage | What it delivers | How it is evaluated |
| --- | --- | --- |
| Data source pilot | A comparison of public CI sources and selected examples from Microsoft TypeScript, Google Guava, and Docker Compose. | Check coverage and run-to-attempt linkage. Use documented examples to test the recovery calculation. |
| [v0.1.0 CI reliability pilot](https://github.com/DanR-ghub/ci-reliability-analytics/releases/tag/v0.1.0) | A reproducible local pipeline and an offline Power BI view of recovery after initial failure. | Compare counts and rates with SQL and reproduce the same sample on a rebuild. |
| [TypeScript cache study](experiments/typescript-go-build-cache-results.md) | A paired estimate of the effect of restoring a Go build cache for a pinned smoke sequence. | Compare the estimate and uncertainty with the preregistered practical threshold. |
| [v0.2.0 CI rerun study](analysis/rerun-study-results.md) | How often a rerun turns a failed run green in ten open-source projects, and what the reruns cost. It follows a [first study of three projects](analysis/three-workflow-rerun-cohort-56d.md). | Match the metrics with independent SQL, and compare the DAX results in the report with SQL. |
| Fabric deployment | A hosted analytics path, subject to workspace access and cost review. | Compare hosted results with the validated local results for the same inputs. |
