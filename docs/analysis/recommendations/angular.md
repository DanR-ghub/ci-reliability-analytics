# Angular (Google)

Pull request runs of [angular/angular](https://github.com/angular/angular) from February 9 to December 13, 2026.

## What to do

- **Fix this job first: `test`.** It ran again after 131 failures and passed 79 times on the same commit, the last time on December 7.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 12,103 |
| Failed runs | 2,437 |
| Failed runs that were rerun | 199 of 2,437 (8.2%) |
| Turned green after a rerun | 116 of 199 (58.3%, 49.7–66.4%) |
| First rerun succeeded | 101 of 199 (50.8%, 41.2–60.3%) |
| Second rerun succeeded | 14 of 31 (45.2%, 29.2–62.2%) |
| Green after a person reran it | 116 of 199 (58.3%) |
| Typical time to green | 30 min |
| Middle half of runs | 12 min – 2.2 h |
| Typical wait before the successful rerun | 22 min |
| Typical length of that rerun | 6 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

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
| `test` | 161 of 237 (67.9%) |
| `devtools` | 32 of 237 (13.5%) |
| `integration-tests` | 31 of 237 (13.1%) |
| `adev` | 18 of 237 (7.6%) |
| `lint` | 16 of 237 (6.8%) |
| `vscode-ng-language-service` | 16 of 237 (6.8%) |
| `zone-js` | 8 of 237 (3.4%) |
| `artifacts` | 5 of 237 (2.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test` | 131 | 79 (60%) |
| `devtools` | 31 | 21 (68%) |
| `vscode-ng-language-service` | 15 | 11 (73%) |
| `adev` | 19 | 7 (37%) |
| `integration-tests` | 26 | 6 (23%) |
| `lint` | 14 | 6 (43%) |
| `zone-js` | 7 | 6 (86%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 2.3 |
| Typical wait removed | 18 min |
| Extra job hours per week | 6 |
| Extra cost per week | $2.77 |
| Cost per run, if the failures nobody reran never pass | $1.21 |
| Cost per run, if they pass half as often as the others | $0.18 |
| Cost per run, if they pass as often as the others | $0.10 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
