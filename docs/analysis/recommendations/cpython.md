# CPython

Pull request runs of [python/cpython](https://github.com/python/cpython) from June 1 to December 6, 2026.

## What to do

- **Fix this job first: `Sanitizers / TSan (free-threading)`.** It ran again after 159 failures and passed 133 times on the same commit, the last time on December 1.
- **Then fix this job: `macOS / build and test (macos-26-intel)`.** It ran again after 140 failures and passed 133 times on the same commit, the last time on December 1.
- **Check the failure before a second rerun.** 42 of 98 second reruns succeeded, compared with 771 of 1,002 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 19,956 |
| Failed runs | 3,829 |
| Failed runs that were rerun | 1,002 of 3,829 (26.2%) |
| Turned green after a rerun | 838 of 1,002 (83.6%, 81.2–85.8%) |
| First rerun succeeded | 771 of 1,002 (76.9%, 74.2–79.4%) |
| Second rerun succeeded | 42 of 98 (42.9%, 33.5–52.7%) |
| Green after a person reran it | 838 of 1,002 (83.6%) |
| Typical time to green | 1.2 h |
| Middle half of runs | 33 min – 10.0 h |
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
| `Sanitizers / TSan (free-threading)` | 195 of 1,084 (18.0%) |
| `macOS / build and test (macos-26-intel)` | 156 of 1,084 (14.4%) |
| `Windows / Build and test (x64, switch-case)` | 67 of 1,084 (6.2%) |
| `iOS` | 63 of 1,084 (5.8%) |
| `Sanitizers / ASan` | 51 of 1,084 (4.7%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 51 of 1,084 (4.7%) |
| `Windows / Build and test (Win32, switch-case)` | 50 of 1,084 (4.6%) |
| `macOS (free-threading) / build and test (macos-26)` | 48 of 1,084 (4.4%) |
| `Docs / Check for removed HTML IDs / Check for removed HTML IDs` | 46 of 1,084 (4.2%) |
| `Android (x86_64)` | 42 of 1,084 (3.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Sanitizers / TSan (free-threading)` | 159 | 133 (84%) |
| `macOS / build and test (macos-26-intel)` | 140 | 133 (95%) |
| `iOS` | 59 | 56 (95%) |
| `Windows / Build and test (x64, switch-case)` | 63 | 55 (87%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 53 | 51 (96%) |
| `Sanitizers / ASan` | 48 | 45 (94%) |
| `Windows / Build and test (Win32, switch-case)` | 47 | 43 (91%) |
| `macOS (free-threading) / build and test (macos-26)` | 44 | 39 (89%) |
| `Android (x86_64)` | 41 | 36 (88%) |
| `Windows / Build and test (x64, tail-call)` | 39 | 36 (92%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 28.6 |
| Typical wait removed | 51 min |
| Extra job hours per week | 116 |
| Extra cost per week | $154 |
| Cost per run, if the failures nobody reran never pass | $5.40 |
| Cost per run, if they pass half as often as the others | $2.24 |
| Cost per run, if they pass as often as the others | $1.41 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
