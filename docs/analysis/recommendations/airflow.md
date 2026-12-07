# Airflow

Pull request runs of [apache/airflow](https://github.com/apache/airflow) from June 1 to November 22, 2026.

## What to do

- **Check the failure before a second rerun.** 16 of 70 second reruns succeeded, compared with 493 of 790 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 32,792 |
| Failed runs | 7,049 |
| Failed runs that were rerun | 790 of 7,049 (11.2%) |
| Turned green after a rerun | 516 of 790 (65.3%, 61.9–68.6%) |
| First rerun succeeded | 493 of 790 (62.4%, 59.0–65.7%) |
| Second rerun succeeded | 16 of 70 (22.9%, 14.6–34.0%) |
| Green after a person reran it | 428 of 669 (64.0%) |
| Green after a bot reran it | 88 of 121 (72.7%) |
| Typical time to green | 1.2 h |
| Middle half of runs | 35 min – 4.6 h |
| Typical wait before the successful rerun | 37 min |
| Typical length of that rerun | 25 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for October 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 239 |
| Job hours at GitHub prices | 227 |
| Job hours on the project's own machines | 292 |
| Estimated cost | $85 |
| Cost per run that turned green | $0.69 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `CI image checks / Static checks` | 137 of 854 (16.0%) |
| `Summarize warnings` | 132 of 854 (15.5%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 97 of 854 (11.4%) |
| `Additional PROD image tests / Test examples of PROD image building` | 91 of 854 (10.7%) |
| `Additional PROD image tests / XCom object storage backend tests with PROD image / XCom object storage backend e2e test` | 76 of 854 (8.9%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 74 of 854 (8.7%) |
| `Additional PROD image tests / Docker Compose quick start with PROD image verifying` | 72 of 854 (8.4%) |
| `Additional PROD image tests / Java SDK e2e tests with PROD image / Java SDK e2e test` | 59 of 854 (6.9%) |
| `CI image checks / Publish documentation and validate versions` | 58 of 854 (6.8%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 58 of 854 (6.8%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `CI image checks / Static checks` | 106 | 76 (72%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 47 | 31 (66%) |
| `Generate constraints / Generate constraints for 3.10 on linux/amd64` | 34 | 28 (82%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 34 | 28 (82%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 28 | 24 (86%) |
| `Additional PROD image tests / Firefox UI e2e tests with PROD image / Firefox UI e2e tests` | 29 | 16 (55%) |
| `Build CI images / Build CI linux/amd64 image 3.11` | 21 | 16 (76%) |
| `Provider distributions tests / Compat 2.11.1:P3.11:-amazon,celer...standard` | 19 | 15 (79%) |
| `CI image checks / Build documentation` | 24 | 14 (58%) |
| `Provider distributions tests / Compat 3.2.2:P3.11:-amazon,celer...standard` | 14 | 14 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 16.2 |
| Typical wait removed | 1.0 h |

The extra cost is unclear, because three ways to estimate it differ too much.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
