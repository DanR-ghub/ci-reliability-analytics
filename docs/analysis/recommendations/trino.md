# Trino

Pull request runs of [trinodb/trino](https://github.com/trinodb/trino) from June 1 to November 29, 2026.

## What to do

- **Find the tests that fail at random.** In the last four weeks, 27 jobs failed at random 81 times.
- **Check the failure before a second rerun.** 30 of 48 second reruns succeeded, compared with 527 of 650 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 9,401 |
| Failed runs | 2,795 |
| Failed runs that were rerun | 650 of 2,795 (23.3%) |
| Turned green after a rerun | 560 of 650 (86.2%, 83.3–88.6%) |
| First rerun succeeded | 527 of 650 (81.1%, 77.9–83.9%) |
| Second rerun succeeded | 30 of 48 (62.5%, 48.4–74.8%) |
| Green after a person reran it | 560 of 650 (86.2%) |
| Typical time to green | 53 min |
| Middle half of runs | 29 min – 2.6 h |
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
| `test (testing/trino-tests)` | 88 of 694 (12.7%) |
| `test (plugin/trino-postgresql)` | 44 of 694 (6.3%) |
| `pt (SuiteTpcds)` | 37 of 694 (5.3%) |
| `test (plugin/trino-iceberg)` | 35 of 694 (5.0%) |
| `test (plugin/trino-hive)` | 28 of 694 (4.0%) |
| `test (plugin/trino-bigquery)` | 26 of 694 (3.7%) |
| `test-other-modules` | 25 of 694 (3.6%) |
| `pt (SuiteCompatibility)` | 24 of 694 (3.5%) |
| `pt (SuiteHiveTransactional)` | 22 of 694 (3.2%) |
| `test (lib/trino-filesystem,lib/trino-filesystem-azure,lib/trino-filesystem-gcs,lib/trino-filesyst...` | 22 of 694 (3.2%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (testing/trino-tests)` | 81 | 74 (91%) |
| `test (plugin/trino-postgresql)` | 42 | 41 (98%) |
| `pt (SuiteTpcds)` | 28 | 28 (100%) |
| `test (plugin/trino-iceberg)` | 30 | 25 (83%) |
| `test (plugin/trino-hive)` | 23 | 21 (91%) |
| `test (plugin/trino-bigquery)` | 22 | 20 (91%) |
| `test (lib/trino-filesystem,lib/trino-filesystem-azure,lib/trino-filesystem-gcs,lib/trino-filesyst...` | 18 | 18 (100%) |
| `pt (default, suite-hive-transactional, )` | 18 | 16 (89%) |
| `test (testing/trino-faulttolerant-tests, test-fault-tolerant-hive)` | 17 | 16 (94%) |
| `pt (SuiteHiveTransactional)` | 14 | 14 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 20.3 |
| Typical wait removed | 25 min |
| Extra job hours per week | 112 |
| Extra cost per week | $43 |
| Cost per run, if the failures nobody reran never pass | $2.12 |
| Cost per run, if they pass half as often as the others | $0.80 |
| Cost per run, if they pass as often as the others | $0.49 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
