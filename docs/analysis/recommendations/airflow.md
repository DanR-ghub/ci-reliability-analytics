# Airflow

Pull request runs of [apache/airflow](https://github.com/apache/airflow) from June 1 to December 20, 2026.

## What to do

- **Move long jobs off Spot machines.** The machine was lost in 272 of 324 random failures.
- **Check the failure before a second rerun.** 18 of 73 second reruns succeeded, compared with 597 of 951 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 39,075 |
| Failed runs | 7,751 |
| Failed runs that were rerun | 951 of 7,751 (12.3%) |
| Turned green after a rerun | 623 of 951 (65.5%, 61.4–69.4%) |
| First rerun succeeded | 597 of 951 (62.8%, 59.0–66.4%) |
| Second rerun succeeded | 18 of 73 (24.7%, 14.0–39.7%) |
| Green after a person reran it | 470 of 741 (63.4%) |
| Green after a bot reran it | 153 of 210 (72.9%) |
| Typical time to green | 1.1 h |
| Middle half of runs | 34 min – 4.0 h |
| Typical wait before the successful rerun | 29 min |
| Typical length of that rerun | 26 min |

The ranges are 95% intervals. They are wider where runs of the same week often fail together ([how certain the rates are](../rerun-study-protocol.md#how-certain-the-rates-are)).

## What do reruns cost?

These are list prices for November 2026, the last complete month of the data, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 139 |
| Job hours at GitHub prices | 84 |
| Job hours on the project's own machines | 133 |
| Estimated cost | $32 |
| Cost per run that turned green | $0.34 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `CI image checks / Static checks` | 174 of 1,020 (17.1%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 107 of 1,020 (10.5%) |
| `Additional PROD image tests / Test examples of PROD image building` | 99 of 1,020 (9.7%) |
| `Additional PROD image tests / XCom object storage backend tests with PROD image / XCom object storage backend e2e test` | 83 of 1,020 (8.1%) |
| `Additional PROD image tests / Docker Compose quick start with PROD image verifying` | 79 of 1,020 (7.7%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 77 of 1,020 (7.5%) |
| `CI image checks / Publish documentation and validate versions` | 71 of 1,020 (7.0%) |
| `Additional PROD image tests / Java SDK e2e tests with PROD image / Java SDK e2e test` | 67 of 1,020 (6.6%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 63 of 1,020 (6.2%) |
| `Build PROD images / Build Airflow and provider distributions` | 59 of 1,020 (5.8%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `CI image checks / Static checks` | 138 | 91 (66%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 49 | 33 (67%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 36 | 30 (83%) |
| `Generate constraints / Generate constraints for 3.10 on linux/amd64` | 34 | 28 (82%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 31 | 27 (87%) |
| `CI image checks / Build documentation` | 40 | 25 (62%) |
| `Provider distributions tests / Compat 3.2.2:P3.11:-amazon,celer...standard` | 27 | 23 (85%) |
| `Build CI images / Build CI linux/amd64 image 3.11` | 33 | 21 (64%) |
| `MySQL tests: core / DB-core:MySQL:8.0:3.11:API...Serialization` | 23 | 21 (91%) |
| `Provider distributions tests / Providers wheel tests` | 23 | 21 (91%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 15.4 |
| Typical wait removed | 1.1 h |

The extra cost is unclear, because three ways to estimate it differ too much.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
