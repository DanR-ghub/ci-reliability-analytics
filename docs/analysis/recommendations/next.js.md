# Next.js

Pull request runs of [vercel/next.js](https://github.com/vercel/next.js) from June 1 to December 20, 2026.

## What to do

- **Fix these jobs first: `test prod / build`, `test dev / build`, `test turbopack dev / build`, `test turbopack production / build`.** Together, their shards ran again after 4,403 failures and passed 3,320 times on the same commit.
- **Check the failure before a second rerun.** 117 of 316 second reruns succeeded, compared with 1,990 of 2,785 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 31,800 |
| Failed runs | 9,985 |
| Failed runs that were rerun | 2,785 of 9,985 (27.9%) |
| Turned green after a rerun | 2,167 of 2,785 (77.8%, 75.2–80.3%) |
| First rerun succeeded | 1,990 of 2,785 (71.5%, 68.6–74.2%) |
| Second rerun succeeded | 117 of 316 (37.0%, 28.7–46.2%) |
| Green after a person reran it | 2,166 of 2,784 (77.8%) |
| Green after a bot reran it | 1 of 1 |
| Typical time to green | 29 min |
| Middle half of runs | 12 min – 2.0 h |
| Typical wait before the successful rerun | 20 min |
| Typical length of that rerun | 5 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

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
| `Test new and changed tests when deployed (1/5) / build` | 381 of 3,284 (11.6%) |
| `Test new and changed tests when deployed (2/5) / build` | 352 of 3,284 (10.7%) |
| `Test new and changed tests when deployed (3/5) / build` | 341 of 3,284 (10.4%) |
| `Test new and changed tests when deployed (5/5) / build` | 341 of 3,284 (10.4%) |
| `Test new and changed tests when deployed (4/5) / build` | 336 of 3,284 (10.2%) |
| `test turbopack production (7/7) / build` | 277 of 3,284 (8.4%) |
| `test turbopack production (5/7) / build` | 271 of 3,284 (8.3%) |
| `test turbopack dev (1/7) / build` | 268 of 3,284 (8.2%) |
| `test turbopack production (6/7) / build` | 264 of 3,284 (8.0%) |
| `test turbopack production (2/7) / build` | 258 of 3,284 (7.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test cargo unit / build` | 203 | 165 (81%) |
| `test turbopack dev (1/7) / build` | 185 | 150 (81%) |
| `test prod (10/10) / build` | 162 | 128 (79%) |
| `test turbopack dev (5/7) / build` | 148 | 121 (82%) |
| `test prod (1/10) / build` | 149 | 115 (77%) |
| `test dev (3/10) / build` | 132 | 112 (85%) |
| `test prod (3/10) / build` | 135 | 112 (83%) |
| `test prod (9/10) / build` | 145 | 109 (75%) |
| `test dev (1/10) / build` | 119 | 107 (90%) |
| `test prod (8/10) / build` | 135 | 107 (79%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 68.6 |
| Typical wait removed | 16 min |
| Extra job hours per week | 232 |
| Extra cost per week | $447 |
| Cost per run, if the failures nobody reran never pass | $6.52 |
| Cost per run, if they pass half as often as the others | $2.84 |
| Cost per run, if they pass as often as the others | $1.82 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
