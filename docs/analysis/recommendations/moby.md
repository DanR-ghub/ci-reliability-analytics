# Moby

Pull request runs of [moby/moby](https://github.com/moby/moby) from June 1 to December 6, 2026.

## What to do

- **Fix this test first: `TestRemoveDeadContainersOnDaemonRestart`.** It failed in 6 runs of 6 pull requests.
- **Rerun the failed jobs once, automatically.** People typically wait 1.8 hours to rerun. Removing the wait costs about $1.55 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,127 |
| Failed runs | 1,320 |
| Failed runs that were rerun | 552 of 1,320 (41.8%) |
| Turned green after a rerun | 479 of 552 (86.8%, 83.7–89.3%) |
| First rerun succeeded | 430 of 552 (77.9%, 74.3–81.2%) |
| Second rerun succeeded | 44 of 63 (69.8%, 57.6–79.8%) |
| Green after a person reran it | 479 of 552 (86.8%) |
| Typical time to green | 2.4 h |
| Middle half of runs | 50 min – 11.0 h |
| Typical wait before the successful rerun | 2.0 h |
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
| `test (amd64, graphdriver) / docker-py` | 120 of 620 (19.4%) |
| `test (amd64, snapshotter) / docker-py` | 97 of 620 (15.6%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 66 of 620 (10.6%) |
| `test (arm64, snapshotter) / docker-py` | 65 of 620 (10.5%) |
| `validate (golangci-lint)` | 58 of 620 (9.4%) |
| `validate (vendor)` | 51 of 620 (8.2%) |
| `validate (generate-files)` | 50 of 620 (8.1%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 49 of 620 (7.9%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-22.04, rootless)` | 49 of 620 (7.9%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 49 of 620 (7.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (amd64, graphdriver) / docker-py` | 96 | 86 (90%) |
| `test (amd64, snapshotter) / docker-py` | 71 | 58 (82%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 44 | 43 (98%) |
| `test (arm64, snapshotter) / docker-py` | 46 | 42 (91%) |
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
| Runs green sooner per week | 15.9 |
| Typical wait removed | 1.8 h |
| Extra job hours per week | 68 |
| Extra cost per week | $25 |
| Cost per run, if the failures nobody reran never pass | $1.55 |
| Cost per run, if they pass half as often as the others | $0.91 |
| Cost per run, if they pass as often as the others | $0.65 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
