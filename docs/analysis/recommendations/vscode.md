# VS Code (Microsoft)

Pull request runs of [microsoft/vscode](https://github.com/microsoft/vscode) from June 1 to December 13, 2026.

## What to do

- **Fix this test first: `Markdown editor pull diagnostics › validates and clears diagnostics with only a custom-editor tab open`.** It failed in 8 runs of 8 pull requests in the four weeks to December 13, the last time on December 10.

`Linux / Electron-Smoke` failed at random 390 times, 35 of them in the last four weeks of the data, the last time on December 4. But in 25 of these 35, the logs name only tests that have [stopped failing](../rerun-study-protocol.md#recommendations), so I give no recommendation for it.

`Windows / Electron` failed at random 379 times, but not once in the last four weeks of the data, the last time on November 3. It may be fixed, renamed, or removed, so I give no recommendation for it.

`macOS / Electron` failed at random 363 times, but not once in the last four weeks of the data, the last time on October 27. It may be fixed, renamed, or removed, so I give no recommendation for it.

I give no recommendation for tests that failed at random often in the last four weeks of the data, but not in the last week. They may be fixed, renamed, removed, or only quiet for now. Their failures also do not count when I choose a job to fix or to start with.

| Test | Failed runs | Pull requests | Last failed |
| --- | ---: | ---: | ---: |
| `Markdown editor bridge › does not isolate adjacent typing when a short paste is queued behind an in-flight write` | 33 | 31 | November 29 |
| `Markdown editor bridge › groups contiguous typing into word-level undo steps` | 31 | 29 | November 29 |
| `Markdown editor bridge › preserves word-level undo boundaries during burst typing without awaiting each write` | 31 | 29 | November 29 |
| `chat - browser tools › click and typing tools can handle dialogs in main, opaque, and nested frames` | 30 | 30 | November 30 |
| `VSCode Smoke Tests (Electron) › Agents Window (Dev Container AgentHost) › Starts a session in a Dev Container` | 14 | 13 | December 4 |
| `git.artifactProvider.worktrees › notifies about a change in the repository when a worktree is removed outside of the repository` | 12 | 12 | November 25 |
| `VSCode Smoke Tests (Electron) › Agents Window (Dev Container handoff) › Continues a task in a new Dev Container session` | 11 | 9 | November 28 |

The job that fails at random most often changes from month to month. From June to November, five different jobs came first. At the end of October the project split its Electron smoke tests into shards, and `Windows / Electron` and `macOS / Electron` last appear in the data on November 3 and 10. In the original window from September 28, `Compile & Hygiene` came first. In 11 of the 16 of its failures that I read, the system killed a process, which usually means that the machine ran out of memory.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 44,225 |
| Failed runs | 8,176 |
| Failed runs that were rerun | 2,857 of 8,176 (34.9%) |
| Turned green after a rerun | 2,353 of 2,857 (82.4%, 80.9–83.7%) |
| First rerun succeeded | 2,084 of 2,857 (72.9%, 70.6–75.2%) |
| Second rerun succeeded | 222 of 331 (67.1%, 61.8–71.9%) |
| Green after a person reran it | 2,336 of 2,837 (82.3%) |
| Green after a bot reran it | 17 of 20 |
| Typical time to green | 27 min |
| Middle half of runs | 16 min – 1.1 h |
| Typical wait before the successful rerun | 10 min |
| Typical length of that rerun | 13 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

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
| `macOS / Electron` | 640 of 3,308 (19.3%) |
| `Windows / Electron` | 621 of 3,308 (18.8%) |
| `Linux / Electron-Smoke` | 475 of 3,308 (14.4%) |
| `Linux / Electron` | 429 of 3,308 (13.0%) |
| `Windows / Electron-Smoke` | 323 of 3,308 (9.8%) |
| `macOS / Electron-Smoke` | 287 of 3,308 (8.7%) |
| `Compile & Hygiene` | 253 of 3,308 (7.6%) |
| `Windows / Remote` | 242 of 3,308 (7.3%) |
| `macOS / Browser` | 239 of 3,308 (7.2%) |
| `Linux / Remote` | 213 of 3,308 (6.4%) |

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
| Runs green sooner per week | 73.8 |
| Typical wait removed | 7 min |
| Extra job hours per week | 102 |
| Extra cost per week | $160 |
| Cost per run, if the failures nobody reran never pass | $2.17 |
| Cost per run, if they pass half as often as the others | $1.12 |
| Cost per run, if they pass as often as the others | $0.76 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
