# CPython

Pull request runs of [python/cpython](https://github.com/python/cpython) from the 8 weeks before November 23, 2026.

## What to do

- **Fix this job first: `Sanitizers / ASan`.** It ran again after 47 failures and passed 44 times on the same commit.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 6,608 |
| Failed runs | 1,163 |
| Failed runs that were rerun | 295 of 1,163 (25.4%) |
| Turned green after a rerun | 257 of 295 (87.1%, 82.8–90.5%) |
| First rerun succeeded | 243 of 295 (82.4%, 77.6–86.3%) |
| Second rerun succeeded | 11 of 17 |
| Green after a person reran it | 257 of 295 (87.1%) |
| Typical time to green | 1.7 h |
| Middle half of runs | 34 min – 14.6 h |
| Typical wait before the successful rerun | 1.3 h |
| Typical length of that rerun | 21 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 315 |
| Job hours at GitHub prices | 158 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $193 |
| Cost per run that turned green | $0.75 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `Sanitizers / ASan` | 50 of 311 (16.1%) |
| `macOS / build and test (macos-26-intel)` | 47 of 311 (15.1%) |
| `Sanitizers / TSan (free-threading)` | 36 of 311 (11.6%) |
| `Sanitizers / MSan` | 25 of 311 (8.0%) |
| `Android (x86_64)` | 24 of 311 (7.7%) |
| `macOS (free-threading) / build and test (macos-26)` | 19 of 311 (6.1%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 17 of 311 (5.5%) |
| `Hypothesis tests on Ubuntu` | 14 of 311 (4.5%) |
| `Sanitizers / UBSan` | 13 of 311 (4.2%) |
| `Emscripten / build and test` | 11 of 311 (3.5%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Sanitizers / ASan` | 47 | 44 (94%) |
| `macOS / build and test (macos-26-intel)` | 43 | 41 (95%) |
| `Sanitizers / TSan (free-threading)` | 34 | 32 (94%) |
| `Android (x86_64)` | 25 | 22 (88%) |
| `Sanitizers / MSan` | 23 | 22 (96%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 18 | 18 (100%) |
| `macOS (free-threading) / build and test (macos-26)` | 17 | 15 (88%) |
| `Sanitizers / UBSan` | 13 | 12 (92%) |
| `Windows (free-threading) / Build and test (x64, tail-call)` | 9 | 9 (100%) |
| `Windows / Build and test (Win32, switch-case)` | 10 | 9 (90%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 30.4 |
| Typical wait removed | 1.0 h |
| Extra job hours per week | 131 |
| Extra cost per week | $167 |
| Cost per run, if the failures nobody reran never pass | $5.48 |
| Cost per run, if they pass half as often as the others | $2.22 |
| Cost per run, if they pass as often as the others | $1.39 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
