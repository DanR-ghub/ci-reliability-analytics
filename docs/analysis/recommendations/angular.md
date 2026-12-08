# Angular (Google)

Pull request runs of [angular/angular](https://github.com/angular/angular) from February 9 to November 29, 2026.

## What to do

- **Fix this job first: `test`.** It ran again after 130 failures and passed 78 times on the same commit, the last time on November 25.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 11,577 |
| Failed runs | 2,361 |
| Failed runs that were rerun | 196 of 2,361 (8.3%) |
| Turned green after a rerun | 114 of 196 (58.2%, 51.2–64.8%) |
| First rerun succeeded | 99 of 196 (50.5%, 43.6–57.4%) |
| Second rerun succeeded | 14 of 31 (45.2%, 29.2–62.2%) |
| Green after a person reran it | 114 of 196 (58.2%) |
| Typical time to green | 31 min |
| Middle half of runs | 11 min – 2.2 h |
| Typical wait before the successful rerun | 23 min |
| Typical length of that rerun | 6 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 21 |
| Job hours at GitHub prices | 2 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $0.86 |
| Cost per run that turned green | $0.07 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test` | 160 of 234 (68.4%) |
| `devtools` | 31 of 234 (13.2%) |
| `integration-tests` | 31 of 234 (13.2%) |
| `adev` | 18 of 234 (7.7%) |
| `lint` | 16 of 234 (6.8%) |
| `vscode-ng-language-service` | 15 of 234 (6.4%) |
| `zone-js` | 8 of 234 (3.4%) |
| `artifacts` | 5 of 234 (2.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test` | 130 | 78 (60%) |
| `devtools` | 30 | 21 (70%) |
| `vscode-ng-language-service` | 14 | 10 (71%) |
| `adev` | 19 | 7 (37%) |
| `integration-tests` | 26 | 6 (23%) |
| `lint` | 14 | 6 (43%) |
| `zone-js` | 7 | 6 (86%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 2.4 |
| Typical wait removed | 19 min |
| Extra job hours per week | 6 |
| Extra cost per week | $2.31 |
| Cost per run, if the failures nobody reran never pass | $0.98 |
| Cost per run, if they pass half as often as the others | $0.15 |
| Cost per run, if they pass as often as the others | $0.08 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
