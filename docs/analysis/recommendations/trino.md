# Trino

Pull request runs of [trinodb/trino](https://github.com/trinodb/trino) from June 1 to December 6, 2026.

## What to do

- **Fix this test first: `TestWorkerRestart.testStartDuringQuery`.** It failed in 18 runs of 17 pull requests.
- **Check the failure before a second rerun.** 30 of 49 second reruns succeeded, compared with 540 of 665 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 9,734 |
| Failed runs | 2,858 |
| Failed runs that were rerun | 665 of 2,858 (23.3%) |
| Turned green after a rerun | 573 of 665 (86.2%, 83.3–88.6%) |
| First rerun succeeded | 540 of 665 (81.2%, 78.1–84.0%) |
| Second rerun succeeded | 30 of 49 (61.2%, 47.2–73.6%) |
| Green after a person reran it | 573 of 665 (86.2%) |
| Typical time to green | 52 min |
| Middle half of runs | 28 min – 2.6 h |
| Typical wait before the successful rerun | 28 min |
| Typical length of that rerun | 19 min |

The ranges are 95% intervals.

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
| `test (testing/trino-tests)` | 89 of 711 (12.5%) |
| `test (plugin/trino-postgresql)` | 44 of 711 (6.2%) |
| `pt (SuiteTpcds)` | 39 of 711 (5.5%) |
| `test (plugin/trino-iceberg)` | 36 of 711 (5.1%) |
| `test (plugin/trino-hive)` | 28 of 711 (3.9%) |
| `pt (SuiteCompatibility)` | 26 of 711 (3.7%) |
| `test (plugin/trino-bigquery)` | 26 of 711 (3.7%) |
| `test-other-modules` | 25 of 711 (3.5%) |
| `pt (SuiteHiveTransactional)` | 24 of 711 (3.4%) |
| `pt (SuiteHdfsImpersonation)` | 23 of 711 (3.2%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (testing/trino-tests)` | 82 | 75 (91%) |
| `test (plugin/trino-postgresql)` | 42 | 41 (98%) |
| `pt (SuiteTpcds)` | 28 | 28 (100%) |
| `test (plugin/trino-iceberg)` | 31 | 26 (84%) |
| `test (plugin/trino-hive)` | 23 | 21 (91%) |
| `test (plugin/trino-bigquery)` | 22 | 20 (91%) |
| `test (lib/trino-filesystem,lib/trino-filesystem-azure,lib/trino-filesystem-gcs,lib/trino-filesyst...` | 18 | 18 (100%) |
| `pt (default, suite-hive-transactional, )` | 18 | 16 (89%) |
| `test (testing/trino-faulttolerant-tests, test-fault-tolerant-hive)` | 17 | 16 (94%) |
| `build-pt` | 17 | 14 (82%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 20.0 |
| Typical wait removed | 25 min |
| Extra job hours per week | 111 |
| Extra cost per week | $43 |
| Cost per run, if the failures nobody reran never pass | $2.13 |
| Cost per run, if they pass half as often as the others | $0.80 |
| Cost per run, if they pass as often as the others | $0.50 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
