# Angular (Google)

Pull request runs of [angular/angular](https://github.com/angular/angular) from February 9 to November 22, 2026.

## What to do

- **Fix this job first: `test`.** It ran again after 129 failures and passed 77 times on the same commit.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 11,343 |
| Failed runs | 2,317 |
| Failed runs that were rerun | 194 of 2,317 (8.4%) |
| Turned green after a rerun | 112 of 194 (57.7%, 50.7–64.5%) |
| First rerun succeeded | 97 of 194 (50.0%, 43.0–57.0%) |
| Second rerun succeeded | 14 of 31 (45.2%, 29.2–62.2%) |
| Green after a person reran it | 112 of 194 (57.7%) |
| Typical time to green | 31 min |
| Middle half of runs | 11 min – 2.3 h |
| Typical wait before the successful rerun | 22 min |
| Typical length of that rerun | 6 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 22 |
| Job hours at GitHub prices | 3 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $1.02 |
| Cost per run that turned green | $0.07 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test` | 159 of 232 (68.5%) |
| `devtools` | 31 of 232 (13.4%) |
| `integration-tests` | 31 of 232 (13.4%) |
| `adev` | 18 of 232 (7.8%) |
| `lint` | 15 of 232 (6.5%) |
| `vscode-ng-language-service` | 15 of 232 (6.5%) |
| `zone-js` | 8 of 232 (3.4%) |
| `artifacts` | 5 of 232 (2.2%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test` | 129 | 77 (60%) |
| `devtools` | 30 | 21 (70%) |
| `vscode-ng-language-service` | 14 | 10 (71%) |
| `adev` | 19 | 7 (37%) |
| `integration-tests` | 26 | 6 (23%) |
| `zone-js` | 7 | 6 (86%) |
| `lint` | 13 | 5 (38%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 2.4 |
| Typical wait removed | 18 min |
| Extra job hours per week | 7 |
| Extra cost per week | $2.40 |
| Cost per run, if the failures nobody reran never pass | $1.01 |
| Cost per run, if they pass half as often as the others | $0.16 |
| Cost per run, if they pass as often as the others | $0.08 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
