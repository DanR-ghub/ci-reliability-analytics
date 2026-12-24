# Airflow

Pull request runs of [apache/airflow](https://github.com/apache/airflow) from June 1 to December 13, 2026.

## What to do

- **Move long jobs off Spot machines.** The machine was lost in 236 of 286 random failures.
- **Check the failure before a second rerun.** 18 of 72 second reruns succeeded, compared with 569 of 914 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 37,143 |
| Failed runs | 7,533 |
| Failed runs that were rerun | 914 of 7,533 (12.1%) |
| Turned green after a rerun | 594 of 914 (65.0%, 60.9–68.9%) |
| First rerun succeeded | 569 of 914 (62.3%, 58.5–65.9%) |
| Second rerun succeeded | 18 of 72 (25.0%, 14.2–40.2%) |
| Green after a person reran it | 459 of 726 (63.2%) |
| Green after a bot reran it | 135 of 188 (71.8%) |
| Typical time to green | 1.1 h |
| Middle half of runs | 34 min – 3.9 h |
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
| `CI image checks / Static checks` | 163 of 980 (16.6%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 103 of 980 (10.5%) |
| `Additional PROD image tests / Test examples of PROD image building` | 96 of 980 (9.8%) |
| `Additional PROD image tests / XCom object storage backend tests with PROD image / XCom object storage backend e2e test` | 80 of 980 (8.2%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 77 of 980 (7.9%) |
| `Additional PROD image tests / Docker Compose quick start with PROD image verifying` | 76 of 980 (7.8%) |
| `CI image checks / Publish documentation and validate versions` | 67 of 980 (6.8%) |
| `Additional PROD image tests / Java SDK e2e tests with PROD image / Java SDK e2e test` | 65 of 980 (6.6%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 62 of 980 (6.3%) |
| `Build PROD images / Build Airflow and provider distributions` | 59 of 980 (6.0%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `CI image checks / Static checks` | 130 | 88 (68%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 49 | 33 (67%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 36 | 30 (83%) |
| `Generate constraints / Generate constraints for 3.10 on linux/amd64` | 34 | 28 (82%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 30 | 26 (87%) |
| `CI image checks / Build documentation` | 38 | 23 (61%) |
| `Provider distributions tests / Compat 3.2.2:P3.11:-amazon,celer...standard` | 23 | 20 (87%) |
| `Provider distributions tests / Providers wheel tests` | 21 | 20 (95%) |
| `MySQL tests: core / DB-core:MySQL:8.0:3.11:API...Serialization` | 20 | 19 (95%) |
| `Provider distributions tests / Compat 2.11.1:P3.11:-amazon,celer...standard` | 25 | 19 (76%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 15.5 |
| Typical wait removed | 1.1 h |

The extra cost is unclear, because three ways to estimate it differ too much.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
