# Product roadmap

| Stage | What it delivers | How it is evaluated |
| --- | --- | --- |
| Data source pilot | A comparison of public CI sources and selected examples from Microsoft TypeScript, Google Guava, and Docker Compose. | Check coverage and run-to-attempt linkage. Use documented examples to test the recovery calculation. |
| [v0.1.0 CI reliability pilot](https://github.com/DanR-ghub/ci-reliability-analytics/releases/tag/v0.1.0) | A reproducible local pipeline and an offline Power BI view of recovery after initial failure. | Compare counts and rates with SQL and reproduce the same sample on a rebuild. |
| [TypeScript cache study](experiments/typescript-go-build-cache-results.md) | A paired estimate of the effect of restoring a Go build cache for a pinned smoke sequence. | Compare the estimate and uncertainty with the preregistered practical threshold. |
| [v0.2.0 CI rerun analysis](analysis/rerun-cohort-v0.2.md) | A cohort-based analysis of reruns, recovery, and repeated job time. Validate 28 UTC days of TypeScript, then run all three workflows over a shared 56-day UTC window. | Reconcile coverage with the source, match metrics with independent SQL, and verify DAX on the packaged report. |
| Fabric deployment | A hosted analytics path, subject to workspace access and cost review. | Compare hosted results with the validated local results for the same inputs. |

The pilot findings and subsequent results will be linked from the [project overview](../README.md).
