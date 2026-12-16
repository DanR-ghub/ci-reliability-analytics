# VS Code (Microsoft)

Pull request runs of [microsoft/vscode](https://github.com/microsoft/vscode) from June 1 to December 6, 2026.

## What to do

- **Fix this job first: `Linux / Electron-Smoke (all shards)`.** It ran again after 482 failures and passed 390 times on the same commit, the last time on December 4.

`Windows / Electron` failed at random 379 times, but not once in the last four weeks of the data, the last time on November 3. It may be fixed, renamed, or removed, so I give no recommendation for it.

`macOS / Electron` failed at random 363 times, but not once in the last four weeks of the data, the last time on October 27. It may be fixed, renamed, or removed, so I give no recommendation for it.

The job that fails at random most often changes from month to month. From June to November, five different jobs came first. At the end of October the project split its Electron smoke tests into shards, and `Windows / Electron` and `macOS / Electron` last appear in the data on November 3 and 10. In the original window from September 28, `Compile & Hygiene` came first. In 11 of the 16 of its failures that I read, the system killed a process, which usually means that the machine ran out of memory.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 42,746 |
| Failed runs | 8,111 |
| Failed runs that were rerun | 2,846 of 8,111 (35.1%) |
| Turned green after a rerun | 2,346 of 2,846 (82.4%, 81.0–83.8%) |
| First rerun succeeded | 2,078 of 2,846 (73.0%, 71.4–74.6%) |
| Second rerun succeeded | 221 of 329 (67.2%, 61.9–72.0%) |
| Green after a person reran it | 2,329 of 2,826 (82.4%) |
| Green after a bot reran it | 17 of 20 |
| Typical time to green | 27 min |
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
| `macOS / Electron` | 640 of 3,295 (19.4%) |
| `Windows / Electron` | 621 of 3,295 (18.8%) |
| `Linux / Electron-Smoke` | 475 of 3,295 (14.4%) |
| `Linux / Electron` | 429 of 3,295 (13.0%) |
| `Windows / Electron-Smoke` | 323 of 3,295 (9.8%) |
| `macOS / Electron-Smoke` | 287 of 3,295 (8.7%) |
| `Compile & Hygiene` | 253 of 3,295 (7.7%) |
| `Windows / Remote` | 242 of 3,295 (7.3%) |
| `macOS / Browser` | 239 of 3,295 (7.3%) |
| `Linux / Remote` | 213 of 3,295 (6.5%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Windows / Electron` | 474 | 379 (80%) |
| `macOS / Electron` | 447 | 363 (81%) |
| `Linux / Electron-Smoke` | 342 | 284 (83%) |
| `Linux / Electron` | 276 | 209 (76%) |
| `Windows / Electron-Smoke` | 230 | 182 (79%) |
| `Compile & Hygiene` | 219 | 155 (71%) |
| `macOS / Electron-Smoke` | 178 | 145 (81%) |
| `macOS / Browser` | 158 | 124 (78%) |
| `Windows / Remote` | 136 | 102 (75%) |
| `Linux / Remote` | 116 | 97 (84%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 76.3 |
| Typical wait removed | 7 min |
| Extra job hours per week | 105 |
| Extra cost per week | $166 |
| Cost per run, if the failures nobody reran never pass | $2.17 |
| Cost per run, if they pass half as often as the others | $1.12 |
| Cost per run, if they pass as often as the others | $0.76 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
