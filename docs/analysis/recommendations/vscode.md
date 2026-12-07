# VS Code (Microsoft)

Pull request runs of [microsoft/vscode](https://github.com/microsoft/vscode) from September 28 to November 29, 2026.

## What to do

- **Fix this job first: `Compile & Hygiene`.** It ran again after 131 failures and passed 107 times on the same commit.

Start with the memory of `Compile & Hygiene`. In 11 of the 16 failures that I read, the system killed a process, which usually means that the machine ran out of memory.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 18,681 |
| Failed runs | 3,085 |
| Failed runs that were rerun | 1,096 of 3,085 (35.5%) |
| Turned green after a rerun | 924 of 1,096 (84.3%, 82.0–86.3%) |
| First rerun succeeded | 833 of 1,096 (76.0%, 73.4–78.4%) |
| Second rerun succeeded | 74 of 107 (69.2%, 59.9–77.1%) |
| Green after a person reran it | 908 of 1,078 (84.2%) |
| Green after a bot reran it | 16 of 18 |
| Typical time to green | 24 min |
| Middle half of runs | 13 min – 51 min |
| Typical wait before the successful rerun | 7 min |
| Typical length of that rerun | 12 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 1,073 |
| Job hours at GitHub prices | 229 |
| Job hours on the project's own machines | 103 |
| Estimated cost | $704 |
| Cost per run that turned green | $0.88 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `Linux / Electron-Smoke` | 223 of 1,216 (18.3%) |
| `Windows / Electron` | 183 of 1,216 (15.0%) |
| `Windows / Electron-Unit` | 160 of 1,216 (13.2%) |
| `Linux / Electron-Unit` | 156 of 1,216 (12.8%) |
| `Compile & Hygiene` | 145 of 1,216 (11.9%) |
| `Linux / Electron-Smoke (shard 3/3)` | 76 of 1,216 (6.2%) |
| `Linux / Remote (integration)` | 64 of 1,216 (5.3%) |
| `Linux / CLI` | 38 of 1,216 (3.1%) |
| `Linux / Electron (extension host)` | 37 of 1,216 (3.0%) |
| `Linux / Electron-Smoke (shard 2/3)` | 36 of 1,216 (3.0%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Compile & Hygiene` | 131 | 107 (82%) |
| `Linux / Electron-Smoke` | 118 | 105 (89%) |
| `Windows / Electron` | 95 | 79 (83%) |
| `Windows / Electron-Unit` | 86 | 67 (78%) |
| `Linux / Remote (integration)` | 64 | 61 (95%) |
| `Linux / Electron-Smoke (shard 3/3)` | 68 | 59 (87%) |
| `Linux / CLI` | 36 | 33 (92%) |
| `Linux / Electron (extension host)` | 36 | 31 (86%) |
| `Linux / Electron-Smoke (shard 2/3)` | 34 | 28 (82%) |
| `Windows / Electron-Smoke (shard 1/3)` | 25 | 24 (96%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 90.8 |
| Typical wait removed | 5 min |
| Extra job hours per week | 128 |
| Extra cost per week | $184 |
| Cost per run, if the failures nobody reran never pass | $2.02 |
| Cost per run, if they pass half as often as the others | $1.05 |
| Cost per run, if they pass as often as the others | $0.71 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
