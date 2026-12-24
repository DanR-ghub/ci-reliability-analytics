# CPython

Pull request runs of [python/cpython](https://github.com/python/cpython) from June 1 to December 13, 2026.

## What to do

- **Fix this job first: `Sanitizers / TSan (free-threading)`.** It ran again after 168 failures and passed 140 times on the same commit, the last time on December 13.
- **Check the failure before a second rerun.** 42 of 98 second reruns succeeded, compared with 791 of 1,026 first ones.

`macOS / build and test (macos-26-intel)` failed at random 134 times, but only 9 times in the last four weeks of the data, less than half as often as usual, so I give no recommendation for it. It last failed at random on December 13.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 20,653 |
| Failed runs | 3,943 |
| Failed runs that were rerun | 1,026 of 3,943 (26.0%) |
| Turned green after a rerun | 859 of 1,026 (83.7%, 79.2–87.4%) |
| First rerun succeeded | 791 of 1,026 (77.1%, 71.3–82.0%) |
| Second rerun succeeded | 42 of 98 (42.9%, 30.9–55.7%) |
| Green after a person reran it | 859 of 1,026 (83.7%) |
| Typical time to green | 1.3 h |
| Middle half of runs | 34 min – 10.0 h |
| Typical wait before the successful rerun | 58 min |
| Typical length of that rerun | 20 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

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
| `Sanitizers / TSan (free-threading)` | 204 of 1,109 (18.4%) |
| `macOS / build and test (macos-26-intel)` | 160 of 1,109 (14.4%) |
| `Windows / Build and test (x64, switch-case)` | 67 of 1,109 (6.0%) |
| `iOS` | 63 of 1,109 (5.7%) |
| `Sanitizers / ASan` | 51 of 1,109 (4.6%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 51 of 1,109 (4.6%) |
| `Windows / Build and test (Win32, switch-case)` | 50 of 1,109 (4.5%) |
| `macOS (free-threading) / build and test (macos-26)` | 48 of 1,109 (4.3%) |
| `Docs / Check for removed HTML IDs / Check for removed HTML IDs` | 46 of 1,109 (4.1%) |
| `Android (x86_64)` | 44 of 1,109 (4.0%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Sanitizers / TSan (free-threading)` | 168 | 140 (83%) |
| `macOS / build and test (macos-26-intel)` | 141 | 134 (95%) |
| `iOS` | 59 | 56 (95%) |
| `Windows / Build and test (x64, switch-case)` | 63 | 55 (87%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 53 | 51 (96%) |
| `Sanitizers / ASan` | 48 | 45 (94%) |
| `Windows / Build and test (Win32, switch-case)` | 47 | 43 (91%) |
| `macOS (free-threading) / build and test (macos-26)` | 44 | 39 (89%) |
| `Android (x86_64)` | 43 | 38 (88%) |
| `Windows / Build and test (x64, tail-call)` | 39 | 36 (92%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 28.2 |
| Typical wait removed | 53 min |
| Extra job hours per week | 116 |
| Extra cost per week | $156 |
| Cost per run, if the failures nobody reran never pass | $5.53 |
| Cost per run, if they pass half as often as the others | $2.29 |
| Cost per run, if they pass as often as the others | $1.44 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
