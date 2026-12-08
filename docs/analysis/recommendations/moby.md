# Moby

Pull request runs of [moby/moby](https://github.com/moby/moby) from June 1 to November 29, 2026.

## What to do

- **Find the tests that fail at random.** In the last four weeks, 46 jobs failed at random 101 times.
- **Rerun the failed jobs once, automatically.** People typically wait 1.7 hours to rerun. Removing the wait costs about $1.56 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,044 |
| Failed runs | 1,296 |
| Failed runs that were rerun | 545 of 1,296 (42.1%) |
| Turned green after a rerun | 473 of 545 (86.8%, 83.7–89.4%) |
| First rerun succeeded | 424 of 545 (77.8%, 74.1–81.1%) |
| Second rerun succeeded | 44 of 63 (69.8%, 57.6–79.8%) |
| Green after a person reran it | 473 of 545 (86.8%) |
| Typical time to green | 2.3 h |
| Middle half of runs | 50 min – 10.8 h |
| Typical wait before the successful rerun | 1.9 h |
| Typical length of that rerun | 22 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 65 |
| Job hours at GitHub prices | 141 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $51 |
| Cost per run that turned green | $1.11 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test (amd64, graphdriver) / docker-py` | 120 of 613 (19.6%) |
| `test (amd64, snapshotter) / docker-py` | 97 of 613 (15.8%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 66 of 613 (10.8%) |
| `test (arm64, snapshotter) / docker-py` | 63 of 613 (10.3%) |
| `validate (golangci-lint)` | 58 of 613 (9.5%) |
| `validate (vendor)` | 51 of 613 (8.3%) |
| `validate (generate-files)` | 50 of 613 (8.2%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 49 of 613 (8.0%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-22.04, rootless)` | 49 of 613 (8.0%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 49 of 613 (8.0%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (amd64, graphdriver) / docker-py` | 96 | 86 (90%) |
| `test (amd64, snapshotter) / docker-py` | 71 | 58 (82%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 44 | 43 (98%) |
| `test (arm64, snapshotter) / docker-py` | 44 | 40 (91%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 29 | 29 (100%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 28 | 26 (93%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04)` | 26 | 24 (92%) |
| `test-unit (arm64, -arm) / unit` | 29 | 23 (79%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-26.04, iptables+firewalld)` | 25 | 21 (84%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04, systemd)` | 22 | 20 (91%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 16.3 |
| Typical wait removed | 1.7 h |
| Extra job hours per week | 70 |
| Extra cost per week | $25 |
| Cost per run, if the failures nobody reran never pass | $1.56 |
| Cost per run, if they pass half as often as the others | $0.92 |
| Cost per run, if they pass as often as the others | $0.66 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
