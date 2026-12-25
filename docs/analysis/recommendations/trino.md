# Trino

Pull request runs of [trinodb/trino](https://github.com/trinodb/trino) from June 1 to December 13, 2026.

## What to do

- **Check the failure before a second rerun.** 31 of 50 second reruns succeeded, compared with 560 of 686 first ones.
- **Start with this job: `build-pt`.** It had 11 of the 81 random failures in the four weeks to December 13.

The second rerun succeeds less often than the first, and their 95% intervals do not overlap, so the rule gives the advice. But the difference can also be chance: with the runs up to December 13, 2026, it was not confirmed after an [adjustment for many comparisons](../rerun-study-protocol.md#many-comparisons) (p = 0.076).

These tests failed at random in the last four weeks of the data, but Trino has fixed them since, so I do not recommend them. Their failures also do not count when I choose a job to fix or to start with.

| Test | Fixed | Last failed |
| --- | ---: | ---: |
| `TestWorkerRestart.testStartDuringQuery` | [November 25](https://github.com/trinodb/trino/pull/32274) | November 25 |
| `TestFlociAzureTls.testClientTrustIsIsolated` | [December 20](https://github.com/trinodb/trino/pull/32586) | November 24 |

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 10,103 |
| Failed runs | 2,941 |
| Failed runs that were rerun | 686 of 2,941 (23.3%) |
| Turned green after a rerun | 594 of 686 (86.6%, 83.0–89.5%) |
| First rerun succeeded | 560 of 686 (81.6%, 77.7–85.0%) |
| Second rerun succeeded | 31 of 50 (62.0%, 48.2–74.1%) |
| Green after a person reran it | 594 of 686 (86.6%) |
| Typical time to green | 53 min |
| Middle half of runs | 28 min – 2.6 h |
| Typical wait before the successful rerun | 28 min |
| Typical length of that rerun | 19 min |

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
| `test (testing/trino-tests)` | 92 of 733 (12.6%) |
| `test (plugin/trino-postgresql)` | 44 of 733 (6.0%) |
| `pt (SuiteTpcds)` | 42 of 733 (5.7%) |
| `test (plugin/trino-iceberg)` | 38 of 733 (5.2%) |
| `pt (SuiteCompatibility)` | 29 of 733 (4.0%) |
| `test (plugin/trino-hive)` | 28 of 733 (3.8%) |
| `test-other-modules` | 28 of 733 (3.8%) |
| `pt (SuiteHiveTransactional)` | 27 of 733 (3.7%) |
| `test (plugin/trino-bigquery)` | 27 of 733 (3.7%) |
| `pt (SuiteHdfsImpersonation)` | 26 of 733 (3.5%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (testing/trino-tests)` | 85 | 78 (92%) |
| `test (plugin/trino-postgresql)` | 42 | 41 (98%) |
| `pt (SuiteTpcds)` | 28 | 28 (100%) |
| `test (plugin/trino-iceberg)` | 33 | 28 (85%) |
| `test (plugin/trino-bigquery)` | 23 | 21 (91%) |
| `test (plugin/trino-hive)` | 23 | 21 (91%) |
| `test (lib/trino-filesystem,lib/trino-filesystem-azure,lib/trino-filesystem-gcs,lib/trino-filesyst...` | 18 | 18 (100%) |
| `build-pt` | 20 | 17 (85%) |
| `pt (default, suite-hive-transactional, )` | 18 | 16 (89%) |
| `test (plugin/trino-cassandra)` | 16 | 16 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 20.0 |
| Typical wait removed | 25 min |
| Extra job hours per week | 110 |
| Extra cost per week | $43 |
| Cost per run, if the failures nobody reran never pass | $2.13 |
| Cost per run, if they pass half as often as the others | $0.80 |
| Cost per run, if they pass as often as the others | $0.50 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
