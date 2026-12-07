# VS Code (Microsoft)

Pull request runs of [microsoft/vscode](https://github.com/microsoft/vscode) from June 1 to November 22, 2026.

## What to do

- **Fix this job first: `Windows / Electron`.** It ran again after 474 failures and passed 379 times on the same commit.

The job that fails at random most often changes from month to month. From June to November, five different jobs came first, and `Windows / Electron` only in June and September. In the original window from September 28, `Compile & Hygiene` came first. In 11 of the 16 of its failures that I read, the system killed a process, which usually means that the machine ran out of memory.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 39,201 |
| Failed runs | 7,643 |
| Failed runs that were rerun | 2,657 of 7,643 (34.8%) |
| Turned green after a rerun | 2,190 of 2,657 (82.4%, 80.9–83.8%) |
| First rerun succeeded | 1,933 of 2,657 (72.8%, 71.0–74.4%) |
| Second rerun succeeded | 211 of 316 (66.8%, 61.4–71.7%) |
| Green after a person reran it | 2,173 of 2,637 (82.4%) |
| Green after a bot reran it | 17 of 20 |
| Typical time to green | 28 min |
| Middle half of runs | 17 min – 1.2 h |
| Typical wait before the successful rerun | 10 min |
| Typical length of that rerun | 14 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 749 |
| Job hours at GitHub prices | 187 |
| Job hours on the project's own machines | 95 |
| Estimated cost | $623 |
| Cost per run that turned green | $1.13 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `macOS / Electron` | 640 of 3,095 (20.7%) |
| `Windows / Electron` | 621 of 3,095 (20.1%) |
| `Linux / Electron-Smoke` | 475 of 3,095 (15.3%) |
| `Linux / Electron` | 429 of 3,095 (13.9%) |
| `Windows / Electron-Smoke` | 323 of 3,095 (10.4%) |
| `macOS / Electron-Smoke` | 287 of 3,095 (9.3%) |
| `Compile & Hygiene` | 252 of 3,095 (8.1%) |
| `Windows / Remote` | 242 of 3,095 (7.8%) |
| `macOS / Browser` | 239 of 3,095 (7.7%) |
| `Linux / Remote` | 213 of 3,095 (6.9%) |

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
| Runs green sooner per week | 76.6 |
| Typical wait removed | 7 min |
| Extra job hours per week | 111 |
| Extra cost per week | $175 |
| Cost per run, if the failures nobody reran never pass | $2.29 |
| Cost per run, if they pass half as often as the others | $1.18 |
| Cost per run, if they pass as often as the others | $0.79 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
