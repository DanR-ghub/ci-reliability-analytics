# Next.js

Pull request runs of [vercel/next.js](https://github.com/vercel/next.js) from September 28 to November 29, 2026.

## What to do

- **Check the failure before a second rerun.** 24 of 57 second reruns succeeded, compared with 556 of 758 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 11,095 |
| Failed runs | 2,822 |
| Failed runs that were rerun | 758 of 2,822 (26.9%) |
| Turned green after a rerun | 591 of 758 (78.0%, 74.9–80.8%) |
| First rerun succeeded | 556 of 758 (73.4%, 70.1–76.4%) |
| Second rerun succeeded | 24 of 57 (42.1%, 30.2–55.0%) |
| Green after a person reran it | 591 of 758 (78.0%) |
| Typical time to green | 23 min |
| Middle half of runs | 10 min – 1.2 h |
| Typical wait before the successful rerun | 11 min |
| Typical length of that rerun | 5 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 739 |
| Job hours at GitHub prices | 580 |
| Job hours on the project's own machines | 0 |
| Estimated cost | $1,035 |
| Cost per run that turned green | $1.97 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `test cargo unit / build` | 103 of 826 (12.5%) |
| `test prod (8/10) / build` | 83 of 826 (10.0%) |
| `test prod (1/10) / build` | 81 of 826 (9.8%) |
| `test turbopack production (6/7) / build` | 78 of 826 (9.4%) |
| `test prod (3/10) / build` | 74 of 826 (9.0%) |
| `test turbopack production (7/7) / build` | 74 of 826 (9.0%) |
| `test turbopack production (5/7) / build` | 73 of 826 (8.8%) |
| `test turbopack production (3/7) / build` | 72 of 826 (8.7%) |
| `test turbopack production (2/7) / build` | 71 of 826 (8.6%) |
| `test prod (10/10) / build` | 67 of 826 (8.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `test cargo unit / build` | 75 | 67 (89%) |
| `test prod (1/10) / build` | 44 | 38 (86%) |
| `test prod (8/10) / build` | 44 | 37 (84%) |
| `test prod (3/10) / build` | 42 | 36 (86%) |
| `test prod (5/10) / build` | 33 | 30 (91%) |
| `Wait for preview tarball` | 37 | 28 (76%) |
| `test prod (10/10) / build` | 33 | 28 (85%) |
| `test prod (2/10) / build` | 33 | 28 (85%) |
| `test dev (6/10) / build` | 29 | 27 (93%) |
| `test prod (6/10) / build` | 32 | 27 (84%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 61.8 |
| Typical wait removed | 10 min |
| Extra job hours per week | 303 |
| Extra cost per week | $542 |
| Cost per run, if the failures nobody reran never pass | $8.77 |
| Cost per run, if they pass half as often as the others | $3.72 |
| Cost per run, if they pass as often as the others | $2.36 |

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
