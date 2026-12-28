# Netty

Pull request runs of [netty/netty](https://github.com/netty/netty) from February 9 to December 20, 2026.

## What to do

- **Make downloads more reliable.** 28 of 39 random failures came from a download or another server, not from a test.

`windows-x86_64-java11-boringssl` failed at random 40 times, but not once in the last four weeks of the data, the last time on October 31. It may be fixed, renamed, or removed, so I give no recommendation for it.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 4,417 |
| Failed runs | 1,916 |
| Failed runs that were rerun | 305 of 1,916 (15.9%) |
| Turned green after a rerun | 198 of 305 (64.9%, 56.6–72.4%) |
| First rerun succeeded | 178 of 305 (58.4%, 50.8–65.5%) |
| Second rerun succeeded | 18 of 33 (54.5%, 33.8–73.8%) |
| Green after a person reran it | 195 of 299 (65.2%) |
| Green after a bot reran it | 3 of 6 |
| Typical time to green | 3.4 h |
| Middle half of runs | 1.5 h – 13.4 h |
| Typical wait before the successful rerun | 2.6 h |
| Typical length of that rerun | 47 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 26 |
| Job hours at GitHub prices | 15 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $13 |
| Cost per run that turned green | $0.70 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `windows-x86_64-java11-boringssl` | 68 of 338 (20.1%) |
| `linux-x86_64-java25 build` | 55 of 338 (16.3%) |
| `windows-x86_64-java25-boringssl` | 44 of 338 (13.0%) |
| `linux-x86_64-java21 build` | 37 of 338 (10.9%) |
| `linux-x86_64-java11-boringssl build` | 35 of 338 (10.4%) |
| `macos-aarch64-java11-boringssl  build` | 34 of 338 (10.1%) |
| `macos-x86_64-java11-boringssl  build` | 34 of 338 (10.1%) |
| `linux-x86_64-java11-awslc build` | 31 of 338 (9.2%) |
| `linux-x86_64-java25-graal build` | 28 of 338 (8.3%) |
| `linux-x86_64-java26 build` | 27 of 338 (8.0%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `windows-x86_64-java11-boringssl` | 54 | 40 (74%) |
| `linux-x86_64-java21 build` | 32 | 25 (78%) |
| `macos-aarch64-java11-boringssl  build` | 30 | 25 (83%) |
| `linux-x86_64-java25 build` | 45 | 24 (53%) |
| `linux-x86_64-java11-boringssl build` | 29 | 22 (76%) |
| `linux-x86_64-java11-awslc build` | 29 | 21 (72%) |
| `macos-x86_64-java11-boringssl  build` | 27 | 21 (78%) |
| `windows-x86_64-java25-boringssl` | 35 | 21 (60%) |
| `linux-x86_64-java11-boringssl-jdk8-tests build` | 23 | 20 (87%) |
| `linux-x86_64-java25-unsafe-buffer build` | 23 | 18 (78%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 3.9 |
| Typical wait removed | 2.3 h |
| Extra job hours per week | 43 |
| Extra cost per week | $43 |
| Cost per run, if the failures nobody reran never pass | $11 |
| Cost per run, if they pass half as often as the others | $3.00 |
| Cost per run, if they pass as often as the others | $1.73 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
