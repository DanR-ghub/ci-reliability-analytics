# CPython

Pull request runs of [python/cpython](https://github.com/python/cpython) from June 1 to November 22, 2026.

## What to do

- **Check the failure before a second rerun.** 39 of 95 second reruns succeeded, compared with 720 of 944 first ones.
- **Fix this job first: `Sanitizers / TSan (free-threading)`.** It ran again after 153 failures and passed 127 times on the same commit.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 18,722 |
| Failed runs | 3,641 |
| Failed runs that were rerun | 944 of 3,641 (25.9%) |
| Turned green after a rerun | 783 of 944 (82.9%, 80.4–85.2%) |
| First rerun succeeded | 720 of 944 (76.3%, 73.5–78.9%) |
| Second rerun succeeded | 39 of 95 (41.1%, 31.7–51.1%) |
| Green after a person reran it | 783 of 944 (82.9%) |
| Typical time to green | 1.2 h |
| Middle half of runs | 33 min – 9.9 h |
| Typical wait before the successful rerun | 56 min |
| Typical length of that rerun | 20 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 192 |
| Job hours at GitHub prices | 101 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $120 |
| Cost per run that turned green | $0.77 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `Sanitizers / TSan (free-threading)` | 189 of 1,022 (18.5%) |
| `macOS / build and test (macos-26-intel)` | 147 of 1,022 (14.4%) |
| `iOS` | 62 of 1,022 (6.1%) |
| `Windows / Build and test (x64, switch-case)` | 60 of 1,022 (5.9%) |
| `Sanitizers / ASan` | 50 of 1,022 (4.9%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 48 of 1,022 (4.7%) |
| `macOS (free-threading) / build and test (macos-26)` | 48 of 1,022 (4.7%) |
| `Windows / Build and test (Win32, switch-case)` | 47 of 1,022 (4.6%) |
| `Docs / Check for removed HTML IDs / Check for removed HTML IDs` | 45 of 1,022 (4.4%) |
| `Windows / Build and test (x64, tail-call)` | 40 of 1,022 (3.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Sanitizers / TSan (free-threading)` | 153 | 127 (83%) |
| `macOS / build and test (macos-26-intel)` | 133 | 126 (95%) |
| `iOS` | 58 | 55 (95%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 50 | 48 (96%) |
| `Windows / Build and test (x64, switch-case)` | 56 | 48 (86%) |
| `Sanitizers / ASan` | 47 | 44 (94%) |
| `Windows / Build and test (Win32, switch-case)` | 44 | 40 (91%) |
| `macOS (free-threading) / build and test (macos-26)` | 44 | 39 (89%) |
| `Windows / Build and test (x64, tail-call)` | 37 | 34 (92%) |
| `Android (x86_64)` | 36 | 31 (86%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 28.8 |
| Typical wait removed | 51 min |
| Extra job hours per week | 118 |
| Extra cost per week | $160 |
| Cost per run, if the failures nobody reran never pass | $5.55 |
| Cost per run, if they pass half as often as the others | $2.29 |
| Cost per run, if they pass as often as the others | $1.44 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
