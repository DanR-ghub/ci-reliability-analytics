# Trino

Pull request runs of [trinodb/trino](https://github.com/trinodb/trino) from the 8 weeks before November 23, 2026.

## What to do

- **Fix this job first: `test (testing/trino-tests)`.** It ran again after 27 failures and passed 26 times on the same commit.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,116 |
| Failed runs | 644 |
| Failed runs that were rerun | 142 of 644 (22.0%) |
| Turned green after a rerun | 125 of 142 (88.0%, 81.7–92.4%) |
| First rerun succeeded | 117 of 142 (82.4%, 75.3–87.8%) |
| Second rerun succeeded | 7 of 11 |
| Green after a person reran it | 125 of 142 (88.0%) |
| Typical time to green | 46 min |
| Middle half of runs | 24 min – 2.6 h |
| Typical wait before the successful rerun | 22 min |
| Typical length of that rerun | 18 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 157 |
| Job hours at GitHub prices | 144 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $56 |
| Cost per run that turned green | $0.45 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test (testing/trino-tests)` | 30 of 153 (19.6%) |
| `test (plugin/trino-iceberg)` | 16 of 153 (10.5%) |
| `test (plugin/trino-hive)` | 14 of 153 (9.2%) |
| `pt (SuiteCompatibility)` | 13 of 153 (8.5%) |
| `pt (SuiteHiveTransactional)` | 12 of 153 (7.8%) |
| `pt (SuiteTwoHives)` | 8 of 153 (5.2%) |
| `test (plugin/trino-base-jdbc, plugin/trino-faker, plugin/trino-geospatial, plugin/trino-memory, plugin/trino-openlineage, plugin/trino-thrift)` | 8 of 153 (5.2%) |
| `pt (SuiteTpcds)` | 7 of 153 (4.6%) |
| `pt (SuiteHiveSpark)` | 6 of 153 (3.9%) |
| `pt (SuiteHmsOnly)` | 6 of 153 (3.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (testing/trino-tests)` | 27 | 26 (96%) |
| `test (plugin/trino-hive)` | 12 | 10 (83%) |
| `test (plugin/trino-iceberg)` | 13 | 9 (69%) |
| `pt (SuiteHiveTransactional)` | 8 | 8 (100%) |
| `test (plugin/trino-base-jdbc, plugin/trino-faker, plugin/trino-geospatial, plugin/trino-memory, plugin/trino-openlineage, plugin/trino-thrift)` | 8 | 8 (100%) |
| `pt (SuiteCompatibility)` | 9 | 6 (67%) |
| `test (plugin/trino-postgresql)` | 5 | 5 (100%) |
| `test (plugin/trino-sqlserver)` | 5 | 5 (100%) |
| `pt (SuiteIcebergVariants)` | 4 | 4 (100%) |
| `pt (SuiteTpcds)` | 4 | 4 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 14.6 |
| Typical wait removed | 18 min |
| Extra job hours per week | 51 |
| Extra cost per week | $20 |
| Cost per run, if the failures nobody reran never pass | $1.40 |
| Cost per run, if they pass half as often as the others | $0.51 |
| Cost per run, if they pass as often as the others | $0.31 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
