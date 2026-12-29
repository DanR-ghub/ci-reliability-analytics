# Trino

Pull request runs of [trinodb/trino](https://github.com/trinodb/trino) from June 1 to December 20, 2026.

## What to do

- **Check the failure before a second rerun.** 32 of 52 second reruns succeeded, compared with 599 of 732 first ones.
- **Start with this job: `build-pt`.** It had 13 of the 107 random failures in the four weeks to December 20.

The second rerun succeeds less often than the first, and their 95% intervals do not overlap, so the rule gives the advice. But the difference can also be chance: with the runs up to December 13, 2026, it was not confirmed after an [adjustment for many comparisons](../rerun-study-protocol.md#many-comparisons) (p = 0.076).

These tests failed at random in the last four weeks of the data, but Trino has fixed them since, so I do not recommend them. Their failures also do not count when I choose a job to fix or to start with.

| Test | Fixed | Last failed |
| --- | ---: | ---: |
| `TestFlociAzureTls.testClientTrustIsIsolated` | [December 20](https://github.com/trinodb/trino/pull/32586) | December 19 |
| `TestWorkerRestart.testStartDuringQuery` | [November 25](https://github.com/trinodb/trino/pull/32274) | November 25 |

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 10,730 |
| Failed runs | 3,111 |
| Failed runs that were rerun | 732 of 3,111 (23.5%) |
| Turned green after a rerun | 634 of 732 (86.6%, 83.3–89.3%) |
| First rerun succeeded | 599 of 732 (81.8%, 78.2–85.0%) |
| Second rerun succeeded | 32 of 52 (61.5%, 48.0–73.5%) |
| Green after a person reran it | 634 of 732 (86.6%) |
| Typical time to green | 53 min |
| Middle half of runs | 28 min – 2.6 h |
| Typical wait before the successful rerun | 29 min |
| Typical length of that rerun | 17 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 76 |
| Job hours at GitHub prices | 64 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $25 |
| Cost per run that turned green | $0.36 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test (testing/trino-tests)` | 93 of 781 (11.9%) |
| `pt (SuiteTpcds)` | 45 of 781 (5.8%) |
| `test (plugin/trino-postgresql)` | 45 of 781 (5.8%) |
| `test (plugin/trino-iceberg)` | 40 of 781 (5.1%) |
| `pt (SuiteCompatibility)` | 33 of 781 (4.2%) |
| `test-other-modules` | 32 of 781 (4.1%) |
| `pt (SuiteHiveTransactional)` | 31 of 781 (4.0%) |
| `pt (SuiteHdfsImpersonation)` | 29 of 781 (3.7%) |
| `test (plugin/trino-hive)` | 29 of 781 (3.7%) |
| `test (plugin/trino-bigquery)` | 28 of 781 (3.6%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (testing/trino-tests)` | 86 | 79 (92%) |
| `test (plugin/trino-postgresql)` | 43 | 42 (98%) |
| `pt (SuiteTpcds)` | 28 | 28 (100%) |
| `test (plugin/trino-iceberg)` | 34 | 28 (82%) |
| `test (plugin/trino-bigquery)` | 24 | 22 (92%) |
| `test (plugin/trino-hive)` | 24 | 22 (92%) |
| `build-pt` | 23 | 20 (87%) |
| `test (lib/trino-filesystem,lib/trino-filesystem-azure,lib/trino-filesystem-gcs,lib/trino-filesyst...` | 18 | 18 (100%) |
| `test (plugin/trino-cassandra)` | 18 | 18 (100%) |
| `pt (default, suite-hive-transactional, )` | 18 | 16 (89%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 20.7 |
| Typical wait removed | 27 min |
| Extra job hours per week | 112 |
| Extra cost per week | $43 |
| Cost per run, if the failures nobody reran never pass | $2.09 |
| Cost per run, if they pass half as often as the others | $0.80 |
| Cost per run, if they pass as often as the others | $0.49 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
