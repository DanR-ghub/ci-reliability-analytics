# CPython

Pull request runs of [python/cpython](https://github.com/python/cpython) from September 28 to November 29, 2026.

## What to do

- **Fix this job first: `macOS / build and test (macos-26-intel)`.** It ran again after 49 failures and passed 47 times on the same commit.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 7,203 |
| Failed runs | 1,244 |
| Failed runs that were rerun | 317 of 1,244 (25.5%) |
| Turned green after a rerun | 279 of 317 (88.0%, 84.0–91.1%) |
| First rerun succeeded | 263 of 317 (83.0%, 78.4–86.7%) |
| Second rerun succeeded | 12 of 18 |
| Green after a person reran it | 279 of 317 (88.0%) |
| Typical time to green | 1.8 h |
| Middle half of runs | 34 min – 14.7 h |
| Typical wait before the successful rerun | 1.3 h |
| Typical length of that rerun | 22 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 307 |
| Job hours at GitHub prices | 157 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $190 |
| Cost per run that turned green | $0.76 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `macOS / build and test (macos-26-intel)` | 54 of 335 (16.1%) |
| `Sanitizers / ASan` | 50 of 335 (14.9%) |
| `Sanitizers / TSan (free-threading)` | 40 of 335 (11.9%) |
| `Android (x86_64)` | 27 of 335 (8.1%) |
| `Sanitizers / MSan` | 27 of 335 (8.1%) |
| `macOS (free-threading) / build and test (macos-26)` | 19 of 335 (5.7%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 17 of 335 (5.1%) |
| `Hypothesis tests on Ubuntu` | 14 of 335 (4.2%) |
| `Sanitizers / UBSan` | 13 of 335 (3.9%) |
| `CIFuzz / cpython3 (memory)` | 12 of 335 (3.6%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `macOS / build and test (macos-26-intel)` | 49 | 47 (96%) |
| `Sanitizers / ASan` | 47 | 44 (94%) |
| `Sanitizers / TSan (free-threading)` | 38 | 36 (95%) |
| `Android (x86_64)` | 28 | 25 (89%) |
| `Sanitizers / MSan` | 25 | 24 (96%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 18 | 18 (100%) |
| `macOS (free-threading) / build and test (macos-26)` | 17 | 15 (88%) |
| `Sanitizers / UBSan` | 13 | 12 (92%) |
| `Windows (free-threading) / Build and test (x64, tail-call)` | 9 | 9 (100%) |
| `Windows / Build and test (Win32, switch-case)` | 10 | 9 (90%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 29.2 |
| Typical wait removed | 1.0 h |
| Extra job hours per week | 128 |
| Extra cost per week | $164 |
| Cost per run, if the failures nobody reran never pass | $5.63 |
| Cost per run, if they pass half as often as the others | $2.29 |
| Cost per run, if they pass as often as the others | $1.43 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
