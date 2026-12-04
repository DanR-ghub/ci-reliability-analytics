# VS Code (Microsoft)

Pull request runs of [microsoft/vscode](https://github.com/microsoft/vscode) from the 8 weeks before November 23, 2026.

## What to do

- **Fix this job first: `Compile & Hygiene`.** It ran again after 131 failures and passed 107 times on the same commit.

Start with the memory of `Compile & Hygiene`. In 11 of the 16 failures that I read, the system killed a process, which usually means that the machine ran out of memory.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 16,728 |
| Failed runs | 2,856 |
| Failed runs that were rerun | 993 of 2,856 (34.8%) |
| Turned green after a rerun | 834 of 993 (84.0%, 81.6–86.1%) |
| First rerun succeeded | 747 of 993 (75.2%, 72.4–77.8%) |
| Second rerun succeeded | 71 of 104 (68.3%, 58.8–76.4%) |
| Green after a person reran it | 818 of 975 (83.9%) |
| Green after a bot reran it | 16 of 18 |
| Typical time to green | 24 min |
| Middle half of runs | 14 min – 53 min |
| Typical wait before the successful rerun | 7 min |
| Typical length of that rerun | 14 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 1,124 |
| Job hours at GitHub prices | 232 |
| Job hours on the project's own machines | 143 |
| Estimated cost | $717 |
| Cost per run that turned green | $0.86 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `Linux / Electron-Smoke` | 223 of 1,112 (20.1%) |
| `Windows / Electron` | 183 of 1,112 (16.5%) |
| `Windows / Electron-Unit` | 160 of 1,112 (14.4%) |
| `Linux / Electron-Unit` | 156 of 1,112 (14.0%) |
| `Compile & Hygiene` | 145 of 1,112 (13.0%) |
| `Linux / Electron-Smoke (shard 3/3)` | 63 of 1,112 (5.7%) |
| `Linux / CLI` | 38 of 1,112 (3.4%) |
| `Linux / Electron-Smoke (shard 2/3)` | 32 of 1,112 (2.9%) |
| `Windows / Electron-Smoke (shard 1/3)` | 30 of 1,112 (2.7%) |
| `Windows (shard 1/2) / Electron-Smoke` | 26 of 1,112 (2.3%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Compile & Hygiene` | 131 | 107 (82%) |
| `Linux / Electron-Smoke` | 118 | 105 (89%) |
| `Windows / Electron` | 95 | 79 (83%) |
| `Windows / Electron-Unit` | 86 | 67 (78%) |
| `Linux / Electron-Smoke (shard 3/3)` | 56 | 48 (86%) |
| `Linux / CLI` | 36 | 33 (92%) |
| `Linux / Electron-Smoke (shard 2/3)` | 30 | 25 (83%) |
| `Windows / Electron-Smoke (shard 1/3)` | 25 | 24 (96%) |
| `Windows (shard 1/2) / Electron-Smoke` | 24 | 23 (96%) |
| `macOS (unit) / Browser` | 24 | 20 (83%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 91.4 |
| Typical wait removed | 5 min |
| Extra job hours per week | 142 |
| Extra cost per week | $202 |
| Cost per run, if the failures nobody reran never pass | $2.21 |
| Cost per run, if they pass half as often as the others | $1.13 |
| Cost per run, if they pass as often as the others | $0.76 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
