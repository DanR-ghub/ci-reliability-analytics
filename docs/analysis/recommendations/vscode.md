# VS Code (Microsoft)

Pull request runs of [microsoft/vscode](https://github.com/microsoft/vscode) from June 1 to November 29, 2026.

## What to do

- **Fix this job first: `Linux / Electron-Smoke (all shards)`.** It ran again after 457 failures and passed 383 times on the same commit, the last time on November 29.

`Windows / Electron` failed at random 379 times, but only 4 times in the last four weeks of the data, the last time on November 3. It may be fixed, renamed, or removed, so I give no recommendation for it.

`macOS / Electron` failed at random 363 times, but not once in the last four weeks of the data, the last time on October 27. It may be fixed, renamed, or removed, so I give no recommendation for it.

The job that fails at random most often changes from month to month. From June to November, five different jobs came first. At the end of October the project split its Electron smoke tests into shards, and `Windows / Electron` and `macOS / Electron` last appear in the data on November 3 and 10. In the original window from September 28, `Compile & Hygiene` came first. In 11 of the 16 of its failures that I read, the system killed a process, which usually means that the machine ran out of memory.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 41,154 |
| Failed runs | 7,872 |
| Failed runs that were rerun | 2,760 of 7,872 (35.1%) |
| Turned green after a rerun | 2,280 of 2,760 (82.6%, 81.1–84.0%) |
| First rerun succeeded | 2,019 of 2,760 (73.2%, 71.5–74.8%) |
| Second rerun succeeded | 214 of 319 (67.1%, 61.8–72.0%) |
| Green after a person reran it | 2,263 of 2,740 (82.6%) |
| Green after a bot reran it | 17 of 20 |
| Typical time to green | 28 min |
| Middle half of runs | 16 min – 1.1 h |
| Typical wait before the successful rerun | 10 min |
| Typical length of that rerun | 13 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 324 |
| Job hours at GitHub prices | 42 |
| Job hours on the project's own machines | 8 |
| Estimated cost | $81 |
| Cost per run that turned green | $0.32 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `macOS / Electron` | 640 of 3,199 (20.0%) |
| `Windows / Electron` | 621 of 3,199 (19.4%) |
| `Linux / Electron-Smoke` | 475 of 3,199 (14.8%) |
| `Linux / Electron` | 429 of 3,199 (13.4%) |
| `Windows / Electron-Smoke` | 323 of 3,199 (10.1%) |
| `macOS / Electron-Smoke` | 287 of 3,199 (9.0%) |
| `Compile & Hygiene` | 252 of 3,199 (7.9%) |
| `Windows / Remote` | 242 of 3,199 (7.6%) |
| `macOS / Browser` | 239 of 3,199 (7.5%) |
| `Linux / Remote` | 213 of 3,199 (6.7%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Windows / Electron` | 474 | 379 (80%) |
| `macOS / Electron` | 447 | 363 (81%) |
| `Linux / Electron-Smoke` | 342 | 284 (83%) |
| `Linux / Electron` | 276 | 209 (76%) |
| `Windows / Electron-Smoke` | 230 | 182 (79%) |
| `Compile & Hygiene` | 218 | 154 (71%) |
| `macOS / Electron-Smoke` | 178 | 145 (81%) |
| `macOS / Browser` | 158 | 124 (78%) |
| `Windows / Remote` | 136 | 102 (75%) |
| `Linux / Remote` | 116 | 97 (84%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 77.0 |
| Typical wait removed | 7 min |
| Extra job hours per week | 108 |
| Extra cost per week | $170 |
| Cost per run, if the failures nobody reran never pass | $2.20 |
| Cost per run, if they pass half as often as the others | $1.14 |
| Cost per run, if they pass as often as the others | $0.77 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
