# Trino

Pull request runs of [trinodb/trino](https://github.com/trinodb/trino) from June 1 to November 22, 2026.

## What to do

- **Check the failure before a second rerun.** 27 of 45 second reruns succeeded, compared with 514 of 633 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 9,041 |
| Failed runs | 2,711 |
| Failed runs that were rerun | 633 of 2,711 (23.3%) |
| Turned green after a rerun | 544 of 633 (85.9%, 83.0–88.4%) |
| First rerun succeeded | 514 of 633 (81.2%, 78.0–84.1%) |
| Second rerun succeeded | 27 of 45 (60.0%, 45.5–73.0%) |
| Green after a person reran it | 544 of 633 (85.9%) |
| Typical time to green | 53 min |
| Middle half of runs | 29 min – 2.6 h |
| Typical wait before the successful rerun | 28 min |
| Typical length of that rerun | 18 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 76 |
| Job hours at GitHub prices | 73 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $29 |
| Cost per run that turned green | $0.51 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test (testing/trino-tests)` | 79 of 674 (11.7%) |
| `test (plugin/trino-postgresql)` | 44 of 674 (6.5%) |
| `test (plugin/trino-iceberg)` | 35 of 674 (5.2%) |
| `pt (SuiteTpcds)` | 34 of 674 (5.0%) |
| `test (plugin/trino-hive)` | 27 of 674 (4.0%) |
| `test (plugin/trino-bigquery)` | 26 of 674 (3.9%) |
| `test-other-modules` | 25 of 674 (3.7%) |
| `test (lib/trino-filesystem,lib/trino-filesystem-azure,lib/trino-filesystem-gcs,lib/trino-filesyst...` | 22 of 674 (3.3%) |
| `pt (default, suite-hive-transactional, )` | 21 of 674 (3.1%) |
| `pt (SuiteCompatibility)` | 20 of 674 (3.0%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (testing/trino-tests)` | 72 | 65 (90%) |
| `test (plugin/trino-postgresql)` | 42 | 41 (98%) |
| `pt (SuiteTpcds)` | 28 | 28 (100%) |
| `test (plugin/trino-iceberg)` | 30 | 25 (83%) |
| `test (plugin/trino-bigquery)` | 22 | 20 (91%) |
| `test (plugin/trino-hive)` | 22 | 20 (91%) |
| `test (lib/trino-filesystem,lib/trino-filesystem-azure,lib/trino-filesystem-gcs,lib/trino-filesyst...` | 18 | 18 (100%) |
| `pt (default, suite-hive-transactional, )` | 18 | 16 (89%) |
| `test (testing/trino-faulttolerant-tests, test-fault-tolerant-hive)` | 17 | 16 (94%) |
| `pt (SuiteHiveTransactional)` | 14 | 14 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 20.6 |
| Typical wait removed | 24 min |
| Extra job hours per week | 111 |
| Extra cost per week | $43 |
| Cost per run, if the failures nobody reran never pass | $2.07 |
| Cost per run, if they pass half as often as the others | $0.79 |
| Cost per run, if they pass as often as the others | $0.48 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
