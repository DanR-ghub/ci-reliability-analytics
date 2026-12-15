# Airflow

Pull request runs of [apache/airflow](https://github.com/apache/airflow) from June 1 to December 6, 2026.

## What to do

- **Find the tests that fail at random.** In the last four weeks, 125 jobs failed at random 247 times.
- **Check the failure before a second rerun.** 16 of 70 second reruns succeeded, compared with 536 of 853 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 35,408 |
| Failed runs | 7,328 |
| Failed runs that were rerun | 853 of 7,328 (11.6%) |
| Turned green after a rerun | 559 of 853 (65.5%, 62.3–68.6%) |
| First rerun succeeded | 536 of 853 (62.8%, 59.5–66.0%) |
| Second rerun succeeded | 16 of 70 (22.9%, 14.6–34.0%) |
| Green after a person reran it | 446 of 700 (63.7%) |
| Green after a bot reran it | 113 of 153 (73.9%) |
| Typical time to green | 1.1 h |
| Middle half of runs | 35 min – 4.5 h |
| Typical wait before the successful rerun | 33 min |
| Typical length of that rerun | 26 min |

The ranges are 95% intervals.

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
| `CI image checks / Static checks` | 146 of 917 (15.9%) |
| `Summarize warnings` | 139 of 917 (15.2%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 100 of 917 (10.9%) |
| `Additional PROD image tests / Test examples of PROD image building` | 94 of 917 (10.3%) |
| `Additional PROD image tests / XCom object storage backend tests with PROD image / XCom object storage backend e2e test` | 78 of 917 (8.5%) |
| `Additional PROD image tests / Docker Compose quick start with PROD image verifying` | 74 of 917 (8.1%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 74 of 917 (8.1%) |
| `CI image checks / Publish documentation and validate versions` | 64 of 917 (7.0%) |
| `Additional PROD image tests / Java SDK e2e tests with PROD image / Java SDK e2e test` | 62 of 917 (6.8%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 62 of 917 (6.8%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `CI image checks / Static checks` | 113 | 82 (73%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 47 | 31 (66%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 36 | 30 (83%) |
| `Generate constraints / Generate constraints for 3.10 on linux/amd64` | 34 | 28 (82%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 29 | 25 (86%) |
| `CI image checks / Build documentation` | 32 | 19 (59%) |
| `Build CI images / Build CI linux/amd64 image 3.11` | 30 | 18 (60%) |
| `Provider distributions tests / Compat 2.11.1:P3.11:-amazon,celer...standard` | 22 | 17 (77%) |
| `Additional PROD image tests / Firefox UI e2e tests with PROD image / Firefox UI e2e tests` | 29 | 16 (55%) |
| `Provider distributions tests / Compat 3.2.2:P3.11:-amazon,celer...standard` | 18 | 16 (89%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 15.7 |
| Typical wait removed | 1.1 h |

The extra cost is unclear, because three ways to estimate it differ too much.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
