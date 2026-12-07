# Moby

Pull request runs of [moby/moby](https://github.com/moby/moby) from September 28 to November 29, 2026.

## What to do

- **Fix this job first: `test (amd64, graphdriver) / docker-py`.** It ran again after 46 failures and passed 40 times on the same commit.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 1,043 |
| Failed runs | 405 |
| Failed runs that were rerun | 155 of 405 (38.3%) |
| Turned green after a rerun | 127 of 155 (81.9%, 75.1–87.2%) |
| First rerun succeeded | 111 of 155 (71.6%, 64.1–78.1%) |
| Second rerun succeeded | 15 of 22 |
| Green after a person reran it | 127 of 155 (81.9%) |
| Typical time to green | 2.1 h |
| Middle half of runs | 46 min – 11.3 h |
| Typical wait before the successful rerun | 1.5 h |
| Typical length of that rerun | 14 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 148 |
| Job hours at GitHub prices | 228 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $83 |
| Cost per run that turned green | $0.79 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test (amd64, graphdriver) / docker-py` | 58 of 176 (33.0%) |
| `test (amd64, snapshotter) / docker-py` | 47 of 176 (26.7%) |
| `test (arm64, snapshotter) / docker-py` | 25 of 176 (14.2%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04)` | 22 of 176 (12.5%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04, systemd)` | 22 of 176 (12.5%) |
| `test (arm64, snapshotter) / integration-cli (DockerCLIBuildSuite)` | 22 of 176 (12.5%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-26.04, userns)` | 17 of 176 (9.7%) |
| `test (amd64, graphdriver) / integration-cli (DockerCLIBuildSuite)` | 17 of 176 (9.7%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-26.04, iptables+firewalld)` | 17 of 176 (9.7%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 17 of 176 (9.7%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (amd64, graphdriver) / docker-py` | 46 | 40 (87%) |
| `test (amd64, snapshotter) / docker-py` | 32 | 23 (72%) |
| `test (arm64, snapshotter) / docker-py` | 17 | 17 (100%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04)` | 13 | 13 (100%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04, systemd)` | 13 | 13 (100%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-26.04, iptables+firewalld)` | 10 | 10 (100%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 9 | 9 (100%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 7 | 7 (100%) |
| `build-dev (amd64, firewalld)` | 6 | 6 (100%) |
| `build-dev (arm64, systemd)` | 6 | 6 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 12.3 |
| Typical wait removed | 1.5 h |
| Extra job hours per week | 72 |
| Extra cost per week | $26 |
| Cost per run, if the failures nobody reran never pass | $2.12 |
| Cost per run, if they pass half as often as the others | $1.17 |
| Cost per run, if they pass as often as the others | $0.81 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
