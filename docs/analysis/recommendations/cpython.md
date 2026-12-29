# CPython

Pull request runs of [python/cpython](https://github.com/python/cpython) from June 1 to December 20, 2026.

## What to do

- **Fix this job first: `macOS / build and test (macos-26-intel)`.** It ran again after 147 failures and passed 139 times on the same commit, the last time on December 19.
- **Check the failure before a second rerun.** 44 of 100 second reruns succeeded, compared with 803 of 1,041 first ones.

`Sanitizers / TSan (free-threading)` failed at random 140 times, 13 of them in the last four weeks of the data, the last time on December 13. But in 5 of these 13, the logs name only tests that have [stopped failing](../rerun-study-protocol.md#recommendations), so I give no recommendation for it.

Since late November 2026, `macOS / build and test (macos-26-intel)` has failed at random mostly because its machine lost the connection to GitHub, not because of a test. Of its 14 failures that were rerun in the four weeks to December 20, only the first four came from a test. The other 10 ended after 45 to 57 minutes with a note that the connection was lost, and left [no log](../rerun-study-protocol.md#why-jobs-fail-at-random). GitHub says that a job can cause this itself, for example if it uses up the processor or the memory, so I do not know whether the job or the machine is to blame. On December 19, the project [made the setup of this job faster](https://github.com/python/cpython/pull/164006), because the job often ran out of time. But from December 21 to 28, at least 18 runs that already had this change lost the connection in the same way. A member of the project also wrote that [the Intel Macs will go away soon](https://github.com/python/cpython/pull/164329).

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 21,531 |
| Failed runs | 4,043 |
| Failed runs that were rerun | 1,041 of 4,043 (25.7%) |
| Turned green after a rerun | 873 of 1,041 (83.9%, 79.4–87.5%) |
| First rerun succeeded | 803 of 1,041 (77.1%, 71.5–82.0%) |
| Second rerun succeeded | 44 of 100 (44.0%, 31.9–56.9%) |
| Green after a person reran it | 873 of 1,041 (83.9%) |
| Typical time to green | 1.3 h |
| Middle half of runs | 34 min – 10.0 h |
| Typical wait before the successful rerun | 59 min |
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
| `Sanitizers / TSan (free-threading)` | 204 of 1,126 (18.1%) |
| `macOS / build and test (macos-26-intel)` | 168 of 1,126 (14.9%) |
| `Windows / Build and test (x64, switch-case)` | 67 of 1,126 (6.0%) |
| `iOS` | 65 of 1,126 (5.8%) |
| `Sanitizers / ASan` | 51 of 1,126 (4.5%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 51 of 1,126 (4.5%) |
| `Windows / Build and test (Win32, switch-case)` | 50 of 1,126 (4.4%) |
| `macOS (free-threading) / build and test (macos-26)` | 49 of 1,126 (4.4%) |
| `Docs / Check for removed HTML IDs / Check for removed HTML IDs` | 47 of 1,126 (4.2%) |
| `Android (x86_64)` | 44 of 1,126 (3.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Sanitizers / TSan (free-threading)` | 168 | 140 (83%) |
| `macOS / build and test (macos-26-intel)` | 147 | 139 (95%) |
| `iOS` | 61 | 58 (95%) |
| `Windows / Build and test (x64, switch-case)` | 63 | 55 (87%) |
| `Windows (free-threading) / Build and test (x64, switch-case)` | 53 | 51 (96%) |
| `Sanitizers / ASan` | 48 | 45 (94%) |
| `Windows / Build and test (Win32, switch-case)` | 47 | 43 (91%) |
| `macOS (free-threading) / build and test (macos-26)` | 45 | 40 (89%) |
| `Android (x86_64)` | 43 | 38 (88%) |
| `Windows / Build and test (x64, tail-call)` | 39 | 36 (92%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 27.7 |
| Typical wait removed | 53 min |
| Extra job hours per week | 117 |
| Extra cost per week | $161 |
| Cost per run, if the failures nobody reran never pass | $5.80 |
| Cost per run, if they pass half as often as the others | $2.38 |
| Cost per run, if they pass as often as the others | $1.49 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
