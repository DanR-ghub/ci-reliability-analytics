# CPython

Pull request runs of [python/cpython](https://github.com/python/cpython) from June 1 to November 29, 2026.

## What to do

- **Fix this job first: `macOS / build and test (macos-26-intel)`.** It ran again after 139 failures and passed 132 times on the same commit, the last time on November 26.
- **Then fix this job: `Sanitizers / TSan (free-threading)`.** It ran again after 157 failures and passed 131 times on the same commit, the last time on November 24.
- **Check the failure before a second rerun.** 40 of 96 second reruns succeeded, compared with 740 of 966 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 19,317 |
| Failed runs | 3,722 |
| Failed runs that were rerun | 966 of 3,722 (26.0%) |
| Turned green after a rerun | 805 of 966 (83.3%, 80.9–85.6%) |
| First rerun succeeded | 740 of 966 (76.6%, 73.8–79.2%) |
| Second rerun succeeded | 40 of 96 (41.7%, 32.3–51.7%) |
| Green after a person reran it | 805 of 966 (83.3%) |
| Typical time to green | 1.2 h |
| Middle half of runs | 33 min – 9.9 h |
| Typical wait before the successful rerun | 56 min |
| Typical length of that rerun | 20 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 115 |
| Job hours at GitHub prices | 55 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $70 |
| Cost per run that turned green | $0.73 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `Sanitizers / TSan (free-threading)` | 193 of 1,046 (18.5%) |
| `macOS / build and test (macos-26-intel)` | 154 of 1,046 (14.7%) |
| `iOS` | 63 of 1,046 (6.0%) |
| `Windows / Build and test (x64, switch-case)` | 61 of 1,046 (5.8%) |
| `Sanitizers / ASan` | 50 of 1,046 (4.8%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 48 of 1,046 (4.6%) |
| `macOS (free-threading) / build and test (macos-26)` | 48 of 1,046 (4.6%) |
| `Windows / Build and test (Win32, switch-case)` | 47 of 1,046 (4.5%) |
| `Docs / Check for removed HTML IDs / Check for removed HTML IDs` | 45 of 1,046 (4.3%) |
| `Android (x86_64)` | 40 of 1,046 (3.8%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `macOS / build and test (macos-26-intel)` | 139 | 132 (95%) |
| `Sanitizers / TSan (free-threading)` | 157 | 131 (83%) |
| `iOS` | 59 | 56 (95%) |
| `Windows / Build and test (x64, switch-case)` | 57 | 49 (86%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 50 | 48 (96%) |
| `Sanitizers / ASan` | 47 | 44 (94%) |
| `Windows / Build and test (Win32, switch-case)` | 44 | 40 (91%) |
| `macOS (free-threading) / build and test (macos-26)` | 44 | 39 (89%) |
| `Android (x86_64)` | 39 | 34 (87%) |
| `Windows / Build and test (x64, tail-call)` | 37 | 34 (92%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 28.5 |
| Typical wait removed | 51 min |
| Extra job hours per week | 117 |
| Extra cost per week | $160 |
| Cost per run, if the failures nobody reran never pass | $5.60 |
| Cost per run, if they pass half as often as the others | $2.31 |
| Cost per run, if they pass as often as the others | $1.45 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
