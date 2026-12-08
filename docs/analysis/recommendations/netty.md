# Netty

Pull request runs of [netty/netty](https://github.com/netty/netty) from February 9 to November 29, 2026.

## What to do

- **Find the tests that fail at random.** In the last four weeks, 16 jobs failed at random 32 times.

`windows-x86_64-java11-boringssl` failed at random 40 times, but not once in the last four weeks of the data, the last time on October 31. It may be fixed, renamed, or removed, so I give no recommendation for it.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,919 |
| Failed runs | 1,776 |
| Failed runs that were rerun | 284 of 1,776 (16.0%) |
| Turned green after a rerun | 183 of 284 (64.4%, 58.7–69.8%) |
| First rerun succeeded | 163 of 284 (57.4%, 51.6–63.0%) |
| Second rerun succeeded | 18 of 32 (56.2%, 39.3–71.8%) |
| Green after a person reran it | 180 of 278 (64.7%) |
| Green after a bot reran it | 3 of 6 |
| Typical time to green | 3.6 h |
| Middle half of runs | 1.5 h – 13.3 h |
| Typical wait before the successful rerun | 2.7 h |
| Typical length of that rerun | 48 min |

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
| `windows-x86_64-java11-boringssl` | 67 of 317 (21.1%) |
| `linux-x86_64-java25 build` | 53 of 317 (16.7%) |
| `windows-x86_64-java25-boringssl` | 40 of 317 (12.6%) |
| `linux-x86_64-java21 build` | 33 of 317 (10.4%) |
| `macos-aarch64-java11-boringssl  build` | 33 of 317 (10.4%) |
| `linux-x86_64-java11-boringssl build` | 32 of 317 (10.1%) |
| `macos-x86_64-java11-boringssl  build` | 31 of 317 (9.8%) |
| `linux-x86_64-java11-awslc build` | 28 of 317 (8.8%) |
| `linux-x86_64-java25-graal build` | 26 of 317 (8.2%) |
| `linux-x86_64-java26 build` | 25 of 317 (7.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `windows-x86_64-java11-boringssl` | 54 | 40 (74%) |
| `macos-aarch64-java11-boringssl  build` | 30 | 25 (83%) |
| `linux-x86_64-java25 build` | 44 | 24 (55%) |
| `linux-x86_64-java21 build` | 29 | 22 (76%) |
| `linux-x86_64-java11-boringssl build` | 27 | 21 (78%) |
| `linux-x86_64-java11-boringssl-jdk8-tests build` | 23 | 20 (87%) |
| `macos-x86_64-java11-boringssl  build` | 26 | 20 (77%) |
| `linux-x86_64-java11-awslc build` | 27 | 19 (70%) |
| `linux-x86_64-java11 build` | 19 | 17 (89%) |
| `windows-x86_64-java25-boringssl` | 31 | 17 (55%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 3.8 |
| Typical wait removed | 2.3 h |
| Extra job hours per week | 43 |
| Extra cost per week | $39 |
| Cost per run, if the failures nobody reran never pass | $10 |
| Cost per run, if they pass half as often as the others | $2.80 |
| Cost per run, if they pass as often as the others | $1.62 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
