# Moby

Pull request runs of [moby/moby](https://github.com/moby/moby) from June 1 to November 22, 2026.

## What to do

- **Rerun the failed jobs once, automatically.** People typically wait 1.8 hours to rerun. Removing the wait costs about $1.48 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 2,881 |
| Failed runs | 1,262 |
| Failed runs that were rerun | 534 of 1,262 (42.3%) |
| Turned green after a rerun | 462 of 534 (86.5%, 83.4–89.2%) |
| First rerun succeeded | 414 of 534 (77.5%, 73.8–80.9%) |
| Second rerun succeeded | 43 of 62 (69.4%, 57.0–79.4%) |
| Green after a person reran it | 462 of 534 (86.5%) |
| Typical time to green | 2.4 h |
| Middle half of runs | 50 min – 11.0 h |
| Typical wait before the successful rerun | 2.0 h |
| Typical length of that rerun | 21 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 83 |
| Job hours at GitHub prices | 87 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $32 |
| Cost per run that turned green | $0.54 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test (amd64, graphdriver) / docker-py` | 117 of 601 (19.5%) |
| `test (amd64, snapshotter) / docker-py` | 95 of 601 (15.8%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 63 of 601 (10.5%) |
| `test (arm64, snapshotter) / docker-py` | 61 of 601 (10.1%) |
| `validate (golangci-lint)` | 56 of 601 (9.3%) |
| `validate (vendor)` | 49 of 601 (8.2%) |
| `validate (generate-files)` | 48 of 601 (8.0%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 47 of 601 (7.8%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-22.04, rootless)` | 47 of 601 (7.8%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 47 of 601 (7.8%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (amd64, graphdriver) / docker-py` | 95 | 85 (89%) |
| `test (amd64, snapshotter) / docker-py` | 71 | 58 (82%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 43 | 42 (98%) |
| `test (arm64, snapshotter) / docker-py` | 44 | 40 (91%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 29 | 29 (100%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 28 | 26 (93%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04)` | 25 | 23 (92%) |
| `test-unit (arm64, -arm) / unit` | 29 | 23 (79%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-22.04, rootless)` | 23 | 20 (87%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-26.04, iptables+firewalld)` | 24 | 20 (83%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 16.6 |
| Typical wait removed | 1.8 h |
| Extra job hours per week | 68 |
| Extra cost per week | $25 |
| Cost per run, if the failures nobody reran never pass | $1.48 |
| Cost per run, if they pass half as often as the others | $0.88 |
| Cost per run, if they pass as often as the others | $0.63 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
