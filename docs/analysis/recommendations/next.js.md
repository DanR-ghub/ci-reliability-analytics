# Next.js

Pull request runs of [vercel/next.js](https://github.com/vercel/next.js) from June 1 to December 6, 2026.

## What to do

- **Fix these jobs first: `test prod / build`, `test dev / build`, `test turbopack dev / build`, `test turbopack production / build`.** Together, their shards ran again after 4,136 failures and passed 3,164 times on the same commit.
- **Check the failure before a second rerun.** 114 of 304 second reruns succeeded, compared with 1,805 of 2,542 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 29,368 |
| Failed runs | 9,287 |
| Failed runs that were rerun | 2,542 of 9,287 (27.4%) |
| Turned green after a rerun | 1,976 of 2,542 (77.7%, 76.1–79.3%) |
| First rerun succeeded | 1,805 of 2,542 (71.0%, 69.2–72.7%) |
| Second rerun succeeded | 114 of 304 (37.5%, 32.2–43.1%) |
| Green after a person reran it | 1,975 of 2,541 (77.7%) |
| Green after a bot reran it | 1 of 1 |
| Typical time to green | 33 min |
| Middle half of runs | 12 min – 2.2 h |
| Typical wait before the successful rerun | 24 min |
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
| `Test new and changed tests when deployed (1/5) / build` | 381 of 3,024 (12.6%) |
| `Test new and changed tests when deployed (2/5) / build` | 352 of 3,024 (11.6%) |
| `Test new and changed tests when deployed (3/5) / build` | 341 of 3,024 (11.3%) |
| `Test new and changed tests when deployed (5/5) / build` | 341 of 3,024 (11.3%) |
| `Test new and changed tests when deployed (4/5) / build` | 336 of 3,024 (11.1%) |
| `test turbopack production (7/7) / build` | 267 of 3,024 (8.8%) |
| `test turbopack dev (1/7) / build` | 258 of 3,024 (8.5%) |
| `test turbopack production (5/7) / build` | 256 of 3,024 (8.5%) |
| `test prod (10/10) / build` | 253 of 3,024 (8.4%) |
| `test prod (2/10) / build` | 246 of 3,024 (8.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test turbopack dev (1/7) / build` | 179 | 149 (83%) |
| `test cargo unit / build` | 175 | 142 (81%) |
| `test prod (10/10) / build` | 159 | 126 (79%) |
| `test turbopack dev (5/7) / build` | 144 | 119 (83%) |
| `test prod (1/10) / build` | 144 | 112 (78%) |
| `test prod (3/10) / build` | 132 | 109 (83%) |
| `test prod (9/10) / build` | 139 | 107 (77%) |
| `test prod (8/10) / build` | 130 | 105 (81%) |
| `test prod (2/10) / build` | 140 | 104 (74%) |
| `test prod (5/10) / build` | 128 | 104 (81%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 66.8 |
| Typical wait removed | 18 min |
| Extra job hours per week | 245 |
| Extra cost per week | $468 |
| Cost per run, if the failures nobody reran never pass | $7.01 |
| Cost per run, if they pass half as often as the others | $3.01 |
| Cost per run, if they pass as often as the others | $1.92 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
