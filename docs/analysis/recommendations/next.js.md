# Next.js

Pull request runs of [vercel/next.js](https://github.com/vercel/next.js) from June 1 to November 29, 2026.

## What to do

- **Fix these jobs first: `test prod / build`, `test dev / build`, `test turbopack dev / build`, `test turbopack production / build`.** Together, their shards ran again after 3,938 failures and passed 2,982 times on the same commit.
- **Check the failure before a second rerun.** 101 of 286 second reruns succeeded, compared with 1,658 of 2,349 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 27,759 |
| Failed runs | 8,807 |
| Failed runs that were rerun | 2,349 of 8,807 (26.7%) |
| Turned green after a rerun | 1,815 of 2,349 (77.3%, 75.5–78.9%) |
| First rerun succeeded | 1,658 of 2,349 (70.6%, 68.7–72.4%) |
| Second rerun succeeded | 101 of 286 (35.3%, 30.0–41.0%) |
| Green after a person reran it | 1,814 of 2,348 (77.3%) |
| Green after a bot reran it | 1 of 1 |
| Typical time to green | 35 min |
| Middle half of runs | 13 min – 2.2 h |
| Typical wait before the successful rerun | 26 min |
| Typical length of that rerun | 5 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 386 |
| Job hours at GitHub prices | 312 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $557 |
| Cost per run that turned green | $2.00 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `Test new and changed tests when deployed (1/5) / build` | 381 of 2,816 (13.5%) |
| `Test new and changed tests when deployed (2/5) / build` | 352 of 2,816 (12.5%) |
| `Test new and changed tests when deployed (3/5) / build` | 341 of 2,816 (12.1%) |
| `Test new and changed tests when deployed (5/5) / build` | 341 of 2,816 (12.1%) |
| `Test new and changed tests when deployed (4/5) / build` | 336 of 2,816 (11.9%) |
| `test turbopack production (7/7) / build` | 249 of 2,816 (8.8%) |
| `test turbopack dev (1/7) / build` | 240 of 2,816 (8.5%) |
| `test turbopack production (5/7) / build` | 236 of 2,816 (8.4%) |
| `test prod (10/10) / build` | 231 of 2,816 (8.2%) |
| `test prod (2/10) / build` | 229 of 2,816 (8.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test turbopack dev (1/7) / build` | 175 | 145 (83%) |
| `test prod (10/10) / build` | 152 | 119 (78%) |
| `test cargo unit / build` | 137 | 114 (83%) |
| `test turbopack dev (5/7) / build` | 136 | 113 (83%) |
| `test prod (1/10) / build` | 139 | 108 (78%) |
| `test prod (3/10) / build` | 127 | 104 (82%) |
| `test prod (9/10) / build` | 134 | 102 (76%) |
| `test prod (8/10) / build` | 126 | 101 (80%) |
| `test prod (2/10) / build` | 136 | 100 (74%) |
| `test prod (5/10) / build` | 123 | 99 (80%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 63.7 |
| Typical wait removed | 21 min |
| Extra job hours per week | 226 |
| Extra cost per week | $436 |
| Cost per run, if the failures nobody reran never pass | $6.84 |
| Cost per run, if they pass half as often as the others | $2.88 |
| Cost per run, if they pass as often as the others | $1.82 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
