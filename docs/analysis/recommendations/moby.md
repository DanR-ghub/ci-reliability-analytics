# Moby

Pull request runs of [moby/moby](https://github.com/moby/moby) from June 1 to December 13, 2026.

## What to do

- **Fix this test first: `TestRemoveDeadContainersOnDaemonRestart`.** It failed in 28 runs of 28 pull requests since September 17, the last time on December 12.
- **Rerun the failed jobs once, automatically.** People typically wait 1.7 hours to rerun. Removing the wait costs about $1.52 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,244 |
| Failed runs | 1,352 |
| Failed runs that were rerun | 565 of 1,352 (41.8%) |
| Turned green after a rerun | 492 of 565 (87.1%, 83.6–89.9%) |
| First rerun succeeded | 443 of 565 (78.4%, 74.2–82.1%) |
| Second rerun succeeded | 44 of 63 (69.8%, 57.6–79.8%) |
| Green after a person reran it | 492 of 565 (87.1%) |
| Typical time to green | 2.3 h |
| Middle half of runs | 50 min – 10.9 h |
| Typical wait before the successful rerun | 1.9 h |
| Typical length of that rerun | 22 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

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
| `test (amd64, graphdriver) / docker-py` | 120 of 633 (19.0%) |
| `test (amd64, snapshotter) / docker-py` | 98 of 633 (15.5%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 67 of 633 (10.6%) |
| `test (arm64, snapshotter) / docker-py` | 65 of 633 (10.3%) |
| `validate (golangci-lint)` | 58 of 633 (9.2%) |
| `validate (vendor)` | 51 of 633 (8.1%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 50 of 633 (7.9%) |
| `validate (generate-files)` | 50 of 633 (7.9%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-22.04, rootless)` | 49 of 633 (7.7%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 49 of 633 (7.7%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (amd64, graphdriver) / docker-py` | 96 | 86 (90%) |
| `test (amd64, snapshotter) / docker-py` | 72 | 59 (82%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 45 | 44 (98%) |
| `test (arm64, snapshotter) / docker-py` | 46 | 42 (91%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 30 | 30 (100%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 28 | 26 (93%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04)` | 26 | 24 (92%) |
| `test-unit (arm64, -arm) / unit` | 29 | 23 (79%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-26.04, iptables+firewalld)` | 26 | 22 (85%) |
| `test-unit (amd64) / unit` | 28 | 21 (75%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 15.8 |
| Typical wait removed | 1.7 h |
| Extra job hours per week | 66 |
| Extra cost per week | $24 |
| Cost per run, if the failures nobody reran never pass | $1.52 |
| Cost per run, if they pass half as often as the others | $0.89 |
| Cost per run, if they pass as often as the others | $0.63 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
