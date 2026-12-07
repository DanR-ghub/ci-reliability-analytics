# Next.js

Pull request runs of [vercel/next.js](https://github.com/vercel/next.js) from June 1 to November 22, 2026.

## What to do

- **Check the failure before a second rerun.** 99 of 284 second reruns succeeded, compared with 1585 of 2258 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 25,712 |
| Failed runs | 8,406 |
| Failed runs that were rerun | 2,258 of 8,406 (26.9%) |
| Turned green after a rerun | 1,740 of 2,258 (77.1%, 75.3–78.7%) |
| First rerun succeeded | 1,585 of 2,258 (70.2%, 68.3–72.0%) |
| Second rerun succeeded | 99 of 284 (34.9%, 29.6–40.6%) |
| Green after a person reran it | 1,739 of 2,257 (77.0%) |
| Green after a bot reran it | 1 of 1 |
| Typical time to green | 36 min |
| Middle half of runs | 13 min – 2.3 h |
| Typical wait before the successful rerun | 27 min |
| Typical length of that rerun | 5 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 353 |
| Job hours at GitHub prices | 267 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $478 |
| Cost per run that turned green | $1.93 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `Test new and changed tests when deployed (1/5) / build` | 381 of 2,728 (14.0%) |
| `Test new and changed tests when deployed (2/5) / build` | 352 of 2,728 (12.9%) |
| `Test new and changed tests when deployed (3/5) / build` | 341 of 2,728 (12.5%) |
| `Test new and changed tests when deployed (5/5) / build` | 341 of 2,728 (12.5%) |
| `Test new and changed tests when deployed (4/5) / build` | 336 of 2,728 (12.3%) |
| `test turbopack production (7/7) / build` | 249 of 2,728 (9.1%) |
| `test turbopack dev (1/7) / build` | 233 of 2,728 (8.5%) |
| `test turbopack production (5/7) / build` | 233 of 2,728 (8.5%) |
| `test prod (10/10) / build` | 231 of 2,728 (8.5%) |
| `test prod (2/10) / build` | 228 of 2,728 (8.4%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test turbopack dev (1/7) / build` | 168 | 138 (82%) |
| `test prod (10/10) / build` | 152 | 119 (78%) |
| `test turbopack dev (5/7) / build` | 134 | 111 (83%) |
| `test cargo unit / build` | 129 | 106 (82%) |
| `test prod (1/10) / build` | 137 | 106 (77%) |
| `test prod (3/10) / build` | 125 | 102 (82%) |
| `test prod (9/10) / build` | 133 | 101 (76%) |
| `test prod (2/10) / build` | 135 | 99 (73%) |
| `test prod (8/10) / build` | 123 | 98 (80%) |
| `test prod (5/10) / build` | 119 | 95 (80%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 63.4 |
| Typical wait removed | 22 min |
| Extra job hours per week | 231 |
| Extra cost per week | $446 |
| Cost per run, if the failures nobody reran never pass | $7.04 |
| Cost per run, if they pass half as often as the others | $2.98 |
| Cost per run, if they pass as often as the others | $1.89 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
