# Trino

Pull request runs of [trinodb/trino](https://github.com/trinodb/trino) from September 28 to November 29, 2026.

## What to do

- **Fix this job first: `test (testing/trino-tests)`.** It ran again after 36 failures and passed 35 times on the same commit.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,476 |
| Failed runs | 728 |
| Failed runs that were rerun | 159 of 728 (21.8%) |
| Turned green after a rerun | 141 of 159 (88.7%, 82.8–92.7%) |
| First rerun succeeded | 130 of 159 (81.8%, 75.0–87.0%) |
| Second rerun succeeded | 10 of 14 |
| Green after a person reran it | 141 of 159 (88.7%) |
| Typical time to green | 48 min |
| Middle half of runs | 25 min – 3.3 h |
| Typical wait before the successful rerun | 24 min |
| Typical length of that rerun | 19 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 152 |
| Job hours at GitHub prices | 137 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $53 |
| Cost per run that turned green | $0.43 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test (testing/trino-tests)` | 39 of 173 (22.5%) |
| `pt (SuiteCompatibility)` | 17 of 173 (9.8%) |
| `test (plugin/trino-iceberg)` | 16 of 173 (9.2%) |
| `pt (SuiteHiveTransactional)` | 15 of 173 (8.7%) |
| `test (plugin/trino-hive)` | 15 of 173 (8.7%) |
| `pt (SuiteTwoHives)` | 11 of 173 (6.4%) |
| `pt (SuiteHmsOnly)` | 10 of 173 (5.8%) |
| `pt (SuiteIceberg)` | 10 of 173 (5.8%) |
| `pt (SuiteIcebergVariants)` | 10 of 173 (5.8%) |
| `pt (SuiteStorageFormatsDetailed)` | 10 of 173 (5.8%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (testing/trino-tests)` | 36 | 35 (97%) |
| `test (plugin/trino-hive)` | 13 | 11 (85%) |
| `test (plugin/trino-iceberg)` | 13 | 9 (69%) |
| `build-pt` | 8 | 8 (100%) |
| `pt (SuiteHiveTransactional)` | 8 | 8 (100%) |
| `test (plugin/trino-base-jdbc, plugin/trino-faker, plugin/trino-geospatial, plugin/trino-memory, plugin/trino-openlineage, plugin/trino-thrift)` | 9 | 8 (89%) |
| `pt (SuiteCompatibility)` | 9 | 6 (67%) |
| `artifact-checks` | 5 | 5 (100%) |
| `test (lib/trino-filesystem, lib/trino-filesystem-azure, lib/trino-filesystem-gcs, lib/trino-filesystem-manager, lib/trino-filesystem-s3, lib/trino-hdfs, lib/trino-hive-formats, plugin/trino-blob-cache-alluxio, plugin/trino-blob-cache-memory)` | 6 | 5 (83%) |
| `test (plugin/trino-postgresql)` | 5 | 5 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 14.4 |
| Typical wait removed | 19 min |
| Extra job hours per week | 58 |
| Extra cost per week | $23 |
| Cost per run, if the failures nobody reran never pass | $1.59 |
| Cost per run, if they pass half as often as the others | $0.57 |
| Cost per run, if they pass as often as the others | $0.35 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
