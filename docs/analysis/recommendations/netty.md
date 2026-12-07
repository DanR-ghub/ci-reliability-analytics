# Netty

Pull request runs of [netty/netty](https://github.com/netty/netty) from February 9 to November 22, 2026.

## What to do

- **Fix this job first: `windows-x86_64-java11-boringssl`.** It ran again after 54 failures and passed 40 times on the same commit.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 3,773 |
| Failed runs | 1,710 |
| Failed runs that were rerun | 272 of 1,710 (15.9%) |
| Turned green after a rerun | 174 of 272 (64.0%, 58.1–69.4%) |
| First rerun succeeded | 154 of 272 (56.6%, 50.7–62.4%) |
| Second rerun succeeded | 18 of 32 (56.2%, 39.3–71.8%) |
| Green after a person reran it | 171 of 266 (64.3%) |
| Green after a bot reran it | 3 of 6 |
| Typical time to green | 3.8 h |
| Middle half of runs | 1.6 h – 13.6 h |
| Typical wait before the successful rerun | 2.9 h |
| Typical length of that rerun | 49 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 13 |
| Job hours at GitHub prices | 12 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $16 |
| Cost per run that turned green | $1.62 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `windows-x86_64-java11-boringssl` | 66 of 305 (21.6%) |
| `linux-x86_64-java25 build` | 52 of 305 (17.0%) |
| `windows-x86_64-java25-boringssl` | 39 of 305 (12.8%) |
| `macos-aarch64-java11-boringssl  build` | 33 of 305 (10.8%) |
| `linux-x86_64-java21 build` | 31 of 305 (10.2%) |
| `macos-x86_64-java11-boringssl  build` | 31 of 305 (10.2%) |
| `linux-x86_64-java11-boringssl build` | 30 of 305 (9.8%) |
| `linux-x86_64-java11-awslc build` | 26 of 305 (8.5%) |
| `linux-x86_64-java25-graal build` | 25 of 305 (8.2%) |
| `linux-x86_64-java26 build` | 24 of 305 (7.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `windows-x86_64-java11-boringssl` | 54 | 40 (74%) |
| `macos-aarch64-java11-boringssl  build` | 30 | 25 (83%) |
| `linux-x86_64-java25 build` | 44 | 24 (55%) |
| `linux-x86_64-java21 build` | 28 | 21 (75%) |
| `linux-x86_64-java11-boringssl build` | 26 | 20 (77%) |
| `macos-x86_64-java11-boringssl  build` | 26 | 20 (77%) |
| `linux-x86_64-java11-boringssl-jdk8-tests build` | 22 | 19 (86%) |
| `linux-x86_64-java11-awslc build` | 26 | 18 (69%) |
| `windows-x86_64-java25-boringssl` | 30 | 16 (53%) |
| `linux-x86_64-java11 build` | 17 | 15 (88%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 3.7 |
| Typical wait removed | 2.3 h |
| Extra job hours per week | 43 |
| Extra cost per week | $39 |
| Cost per run, if the failures nobody reran never pass | $11 |
| Cost per run, if they pass half as often as the others | $2.88 |
| Cost per run, if they pass as often as the others | $1.66 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
