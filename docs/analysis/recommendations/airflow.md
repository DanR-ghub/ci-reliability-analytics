# Airflow

Pull request runs of [apache/airflow](https://github.com/apache/airflow) from the 8 weeks before November 23, 2026.

## What to do

- **Check the failure before a second rerun.** 5 of 30 second reruns succeeded, compared with 225 of 359 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 12,940 |
| Failed runs | 2,253 |
| Failed runs that were rerun | 359 of 2,253 (15.9%) |
| Turned green after a rerun | 233 of 359 (64.9%, 59.8–69.7%) |
| First rerun succeeded | 225 of 359 (62.7%, 57.6–67.5%) |
| Second rerun succeeded | 5 of 30 (16.7%, 7.3–33.6%) |
| Green after a person reran it | 145 of 238 (60.9%) |
| Green after a bot reran it | 88 of 121 (72.7%) |
| Typical time to green | 48 min |
| Middle half of runs | 27 min – 2.2 h |
| Typical wait before the successful rerun | 11 min |
| Typical length of that rerun | 25 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 404 |
| Job hours at GitHub prices | 329 |
| Job hours on the project's own machines | 399 |
| Estimated cost | $124 |
| Cost per run that turned green | $0.53 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `CI image checks / Static checks` | 57 of 396 (14.4%) |
| `Additional PROD image tests / Test examples of PROD image building` | 55 of 396 (13.9%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 54 of 396 (13.6%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 46 of 396 (11.6%) |
| `Build PROD images / Build PROD Regular image 3.11` | 39 of 396 (9.8%) |
| `CI image checks / Build documentation` | 39 of 396 (9.8%) |
| `Additional PROD image tests / XCom object storage backend tests with PROD image / XCom object storage backend e2e test` | 37 of 396 (9.3%) |
| `CI image checks / Publish documentation and validate versions` | 37 of 396 (9.3%) |
| `Additional PROD image tests / Docker Compose quick start with PROD image verifying` | 36 of 396 (9.1%) |
| `Provider distributions tests / Compat 2.11.1:P3.11:-amazon,celer...standard` | 32 of 396 (8.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 34 | 28 (82%) |
| `CI image checks / Static checks` | 33 | 25 (76%) |
| `Build CI images / Build CI linux/amd64 image 3.11` | 20 | 15 (75%) |
| `Provider distributions tests / Compat 2.11.1:P3.11:-amazon,celer...standard` | 19 | 15 (79%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 19 | 14 (74%) |
| `CI image checks / Build documentation` | 24 | 14 (58%) |
| `Provider distributions tests / Compat 3.2.2:P3.11:-amazon,celer...standard` | 14 | 14 (100%) |
| `Provider distributions tests / Compat 3.3.2:P3.11:-amazon,celer...standard` | 13 | 13 (100%) |
| `Provider distributions tests / Compat 3.1.8:P3.11:-amazon,celer...standard` | 11 | 11 (100%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 11 | 10 (91%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 17.2 |
| Typical wait removed | 46 min |

The extra cost is unclear, because three ways to estimate it differ too much.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
