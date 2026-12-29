# Moby

Pull request runs of [moby/moby](https://github.com/moby/moby) from June 1 to December 20, 2026.

## What to do

- **Fix this test first: `TestRemoveDeadContainersOnDaemonRestart`.** It failed in 5 runs of 5 pull requests in the four weeks to December 20, the last time on December 18.
- **Rerun the failed jobs once, automatically.** People typically wait 1.7 hours to rerun. Removing the wait costs about $1.51 per run.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,318 |
| Failed runs | 1,377 |
| Failed runs that were rerun | 571 of 1,377 (41.5%) |
| Turned green after a rerun | 498 of 571 (87.2%, 83.7–90.0%) |
| First rerun succeeded | 448 of 571 (78.5%, 74.3–82.1%) |
| Second rerun succeeded | 45 of 64 (70.3%, 58.2–80.1%) |
| Green after a person reran it | 498 of 571 (87.2%) |
| Typical time to green | 2.3 h |
| Middle half of runs | 51 min – 11.0 h |
| Typical wait before the successful rerun | 2.0 h |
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
| `test (amd64, graphdriver) / docker-py` | 120 of 640 (18.8%) |
| `test (amd64, snapshotter) / docker-py` | 98 of 640 (15.3%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 67 of 640 (10.5%) |
| `test (arm64, snapshotter) / docker-py` | 65 of 640 (10.2%) |
| `validate (golangci-lint)` | 58 of 640 (9.1%) |
| `validate (vendor)` | 51 of 640 (8.0%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 50 of 640 (7.8%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 50 of 640 (7.8%) |
| `validate (generate-files)` | 50 of 640 (7.8%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-22.04, rootless)` | 49 of 640 (7.7%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test (amd64, graphdriver) / docker-py` | 96 | 86 (90%) |
| `test (amd64, snapshotter) / docker-py` | 72 | 59 (82%) |
| `test (arm64, snapshotter) / integration-cli (DockerSwarmSuite)` | 45 | 44 (98%) |
| `test (arm64, snapshotter) / docker-py` | 46 | 42 (91%) |
| `test (amd64, graphdriver) / integration-cli (DockerSwarmSuite)` | 30 | 30 (100%) |
| `test (amd64, snapshotter) / integration-cli (DockerSwarmSuite)` | 29 | 27 (93%) |
| `test (amd64, graphdriver) / integration (amd64, ubuntu-22.04)` | 26 | 24 (92%) |
| `test-unit (arm64, -arm) / unit` | 29 | 23 (79%) |
| `test (amd64, snapshotter) / integration (amd64, ubuntu-26.04, iptables+firewalld)` | 26 | 22 (85%) |
| `test-unit (amd64) / unit` | 29 | 22 (76%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 15.4 |
| Typical wait removed | 1.7 h |
| Extra job hours per week | 64 |
| Extra cost per week | $23 |
| Cost per run, if the failures nobody reran never pass | $1.51 |
| Cost per run, if they pass half as often as the others | $0.89 |
| Cost per run, if they pass as often as the others | $0.63 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
