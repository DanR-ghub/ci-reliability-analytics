# Next.js

Pull request runs of [vercel/next.js](https://github.com/vercel/next.js) from the 8 weeks before November 23, 2026.

## What to do

- **Check the failure before a second rerun.** 22 of 55 second reruns succeeded, compared with 483 of 667 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 9,048 |
| Failed runs | 2,421 |
| Failed runs that were rerun | 667 of 2,421 (27.6%) |
| Turned green after a rerun | 516 of 667 (77.4%, 74.0–80.4%) |
| First rerun succeeded | 483 of 667 (72.4%, 68.9–75.7%) |
| Second rerun succeeded | 22 of 55 (40.0%, 28.1–53.2%) |
| Green after a person reran it | 516 of 667 (77.4%) |
| Typical time to green | 24 min |
| Middle half of runs | 10 min – 1.2 h |
| Typical wait before the successful rerun | 11 min |
| Typical length of that rerun | 5 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 746 |
| Job hours at GitHub prices | 586 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $1,042 |
| Cost per run that turned green | $2.02 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test cargo unit / build` | 95 of 738 (12.9%) |
| `test prod (8/10) / build` | 80 of 738 (10.8%) |
| `test prod (1/10) / build` | 79 of 738 (10.7%) |
| `test turbopack production (6/7) / build` | 78 of 738 (10.6%) |
| `test turbopack production (7/7) / build` | 74 of 738 (10.0%) |
| `test prod (3/10) / build` | 72 of 738 (9.8%) |
| `test turbopack production (2/7) / build` | 71 of 738 (9.6%) |
| `test turbopack production (3/7) / build` | 71 of 738 (9.6%) |
| `test turbopack production (5/7) / build` | 70 of 738 (9.5%) |
| `test prod (10/10) / build` | 67 of 738 (9.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test cargo unit / build` | 67 | 59 (88%) |
| `test prod (1/10) / build` | 42 | 36 (86%) |
| `test prod (3/10) / build` | 40 | 34 (85%) |
| `test prod (8/10) / build` | 41 | 34 (83%) |
| `test prod (10/10) / build` | 33 | 28 (85%) |
| `test prod (2/10) / build` | 32 | 27 (84%) |
| `Wait for preview tarball` | 34 | 26 (76%) |
| `test prod (5/10) / build` | 29 | 26 (90%) |
| `test prod (6/10) / build` | 30 | 25 (83%) |
| `test prod (9/10) / build` | 29 | 25 (86%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 60.4 |
| Typical wait removed | 11 min |
| Extra job hours per week | 325 |
| Extra cost per week | $581 |
| Cost per run, if the failures nobody reran never pass | $9.62 |
| Cost per run, if they pass half as often as the others | $4.16 |
| Cost per run, if they pass as often as the others | $2.65 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
