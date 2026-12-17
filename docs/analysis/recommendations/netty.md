# Netty

Pull request runs of [netty/netty](https://github.com/netty/netty) from February 9 to December 6, 2026.

## What to do

- **Make downloads more reliable.** 36 of 43 random failures came from a download or another server, not from a test.

`windows-x86_64-java11-boringssl` failed at random 40 times, but not once in the last four weeks of the data, the last time on October 31. It may be fixed, renamed, or removed, so I give no recommendation for it.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 4,070 |
| Failed runs | 1,831 |
| Failed runs that were rerun | 295 of 1,831 (16.1%) |
| Turned green after a rerun | 194 of 295 (65.8%, 60.2–70.9%) |
| First rerun succeeded | 174 of 295 (59.0%, 53.3–64.4%) |
| Second rerun succeeded | 18 of 32 (56.2%, 39.3–71.8%) |
| Green after a person reran it | 191 of 289 (66.1%) |
| Green after a bot reran it | 3 of 6 |
| Typical time to green | 3.4 h |
| Middle half of runs | 1.5 h – 13.4 h |
| Typical wait before the successful rerun | 2.6 h |
| Typical length of that rerun | 47 min |

The ranges are 95% intervals.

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
| `windows-x86_64-java11-boringssl` | 67 of 328 (20.4%) |
| `linux-x86_64-java25 build` | 53 of 328 (16.2%) |
| `windows-x86_64-java25-boringssl` | 42 of 328 (12.8%) |
| `linux-x86_64-java21 build` | 36 of 328 (11.0%) |
| `macos-aarch64-java11-boringssl  build` | 33 of 328 (10.1%) |
| `linux-x86_64-java11-boringssl build` | 32 of 328 (9.8%) |
| `macos-x86_64-java11-boringssl  build` | 32 of 328 (9.8%) |
| `linux-x86_64-java11-awslc build` | 29 of 328 (8.8%) |
| `linux-x86_64-java25-graal build` | 27 of 328 (8.2%) |
| `linux-x86_64-java26 build` | 26 of 328 (7.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `windows-x86_64-java11-boringssl` | 54 | 40 (74%) |
| `linux-x86_64-java21 build` | 32 | 25 (78%) |
| `macos-aarch64-java11-boringssl  build` | 30 | 25 (83%) |
| `linux-x86_64-java25 build` | 44 | 24 (55%) |
| `linux-x86_64-java11-boringssl build` | 27 | 21 (78%) |
| `macos-x86_64-java11-boringssl  build` | 27 | 21 (78%) |
| `linux-x86_64-java11-awslc build` | 28 | 20 (71%) |
| `linux-x86_64-java11-boringssl-jdk8-tests build` | 23 | 20 (87%) |
| `windows-x86_64-java25-boringssl` | 33 | 19 (58%) |
| `linux-x86_64-java11 build` | 19 | 17 (89%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 4.0 |
| Typical wait removed | 2.3 h |
| Extra job hours per week | 43 |
| Extra cost per week | $39 |
| Cost per run, if the failures nobody reran never pass | $9.86 |
| Cost per run, if they pass half as often as the others | $2.70 |
| Cost per run, if they pass as often as the others | $1.56 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
