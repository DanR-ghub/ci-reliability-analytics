# Next.js

Pull request runs of [vercel/next.js](https://github.com/vercel/next.js) from June 1 to December 13, 2026.

## What to do

- **Fix these jobs first: `test prod / build`, `test dev / build`, `test turbopack dev / build`, `test turbopack production / build`.** Together, their shards ran again after 4,226 failures and passed 3,196 times on the same commit.
- **Check the failure before a second rerun.** 115 of 312 second reruns succeeded, compared with 1,868 of 2,636 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 30,576 |
| Failed runs | 9,616 |
| Failed runs that were rerun | 2,636 of 9,616 (27.4%) |
| Turned green after a rerun | 2,041 of 2,636 (77.4%, 74.7–79.9%) |
| First rerun succeeded | 1,868 of 2,636 (70.9%, 68.0–73.5%) |
| Second rerun succeeded | 115 of 312 (36.9%, 28.4–46.2%) |
| Green after a person reran it | 2,040 of 2,635 (77.4%) |
| Green after a bot reran it | 1 of 1 |
| Typical time to green | 31 min |
| Middle half of runs | 12 min – 2.1 h |
| Typical wait before the successful rerun | 22 min |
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
| `Test new and changed tests when deployed (1/5) / build` | 381 of 3,129 (12.2%) |
| `Test new and changed tests when deployed (2/5) / build` | 352 of 3,129 (11.2%) |
| `Test new and changed tests when deployed (3/5) / build` | 341 of 3,129 (10.9%) |
| `Test new and changed tests when deployed (5/5) / build` | 341 of 3,129 (10.9%) |
| `Test new and changed tests when deployed (4/5) / build` | 336 of 3,129 (10.7%) |
| `test turbopack production (7/7) / build` | 268 of 3,129 (8.6%) |
| `test turbopack dev (1/7) / build` | 264 of 3,129 (8.4%) |
| `test turbopack production (5/7) / build` | 261 of 3,129 (8.3%) |
| `test prod (10/10) / build` | 254 of 3,129 (8.1%) |
| `test turbopack production (2/7) / build` | 250 of 3,129 (8.0%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test cargo unit / build` | 193 | 155 (80%) |
| `test turbopack dev (1/7) / build` | 184 | 149 (81%) |
| `test prod (10/10) / build` | 160 | 126 (79%) |
| `test turbopack dev (5/7) / build` | 147 | 120 (82%) |
| `test prod (1/10) / build` | 145 | 112 (77%) |
| `test prod (3/10) / build` | 133 | 110 (83%) |
| `test prod (9/10) / build` | 142 | 107 (75%) |
| `test prod (8/10) / build` | 132 | 105 (80%) |
| `test prod (2/10) / build` | 141 | 104 (74%) |
| `test prod (5/10) / build` | 128 | 104 (81%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 66.7 |
| Typical wait removed | 17 min |
| Extra job hours per week | 239 |
| Extra cost per week | $459 |
| Cost per run, if the failures nobody reran never pass | $6.88 |
| Cost per run, if they pass half as often as the others | $2.96 |
| Cost per run, if they pass as often as the others | $1.89 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
