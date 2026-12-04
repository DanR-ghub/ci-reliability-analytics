# Moby

Pull request runs of [moby/moby](https://github.com/moby/moby) from the 8 weeks before November 23, 2026.

## What to do

- **Fix this job first: `test (amd64, graphdriver) / docker-py`.** It ran again after 45 failures and passed 39 times on the same commit.
- **Rerun the failed jobs once, automatically.** People typically wait 1.5 hours to rerun. Removing the wait costs about $1.81 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 880 |
| Failed runs | 371 |
| Failed runs that were rerun | 144 of 371 (38.8%) |
| Turned green after a rerun | 116 of 144 (80.6%, 73.3–86.2%) |
| First rerun succeeded | 101 of 144 (70.1%, 62.2–77.0%) |
| Second rerun succeeded | 14 of 21 |
| Green after a person reran it | 116 of 144 (80.6%) |
| Typical time to green | 2.1 h |
| Middle half of runs | 46 min – 11.5 h |
| Typical wait before the successful rerun | 1.6 h |
| Typical length of that rerun | 12 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 167 |
| Job hours at GitHub prices | 233 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $85 |
| Cost per run that turned green | $0.73 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test (amd64, graphdriver) / docker-py` | 55 of 164 (33.5%) |
| `test (amd64, snapshotter) / docker-py` | 45 of 164 (27.4%) |
| `test (arm64, snapshotter) / docker-py` | 23 of 164 (14.0%) |
| `test (arm64, snapshotter) / integration-cli (DockerCLIBuildSuite)` | 20 of 164 (12.2%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04)` | 19 of 164 (11.6%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04, systemd)` | 19 of 164 (11.6%) |
| `test (amd64, graphdriver) / integration-cli (DockerCLIBuildSuite)` | 15 of 164 (9.1%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-26.04, userns)` | 14 of 164 (8.5%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-26.04, iptables+firewalld)` | 14 of 164 (8.5%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 14 of 164 (8.5%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (amd64, graphdriver) / docker-py` | 45 | 39 (87%) |
| `test (amd64, snapshotter) / docker-py` | 32 | 23 (72%) |
| `test (arm64, snapshotter) / docker-py` | 17 | 17 (100%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04)` | 12 | 12 (100%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04, systemd)` | 12 | 12 (100%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-26.04, iptables+firewalld)` | 9 | 9 (100%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 8 | 8 (100%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 7 | 7 (100%) |
| `test (arm64, snapshotter) / integration-cli (DockerCLIBuildSuite)` | 10 | 6 (60%) |
| `build-dev (amd64, firewalld)` | 5 | 5 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 12.6 |
| Typical wait removed | 1.5 h |
| Extra job hours per week | 63 |
| Extra cost per week | $23 |
| Cost per run, if the failures nobody reran never pass | $1.81 |
| Cost per run, if they pass half as often as the others | $1.01 |
| Cost per run, if they pass as often as the others | $0.70 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
