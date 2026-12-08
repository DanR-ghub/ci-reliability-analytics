# Airflow

Pull request runs of [apache/airflow](https://github.com/apache/airflow) from June 1 to November 29, 2026.

## What to do

- **Find the tests that fail at random.** In the last four weeks, 78 jobs failed at random 186 times.
- **Check the failure before a second rerun.** 16 of 70 second reruns succeeded, compared with 502 of 801 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 33,756 |
| Failed runs | 7,124 |
| Failed runs that were rerun | 801 of 7,124 (11.2%) |
| Turned green after a rerun | 525 of 801 (65.5%, 62.2–68.8%) |
| First rerun succeeded | 502 of 801 (62.7%, 59.3–66.0%) |
| Second rerun succeeded | 16 of 70 (22.9%, 14.6–34.0%) |
| Green after a person reran it | 432 of 674 (64.1%) |
| Green after a bot reran it | 93 of 127 (73.2%) |
| Typical time to green | 1.2 h |
| Middle half of runs | 35 min – 4.6 h |
| Typical wait before the successful rerun | 35 min |
| Typical length of that rerun | 25 min |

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
| `CI image checks / Static checks` | 139 of 865 (16.1%) |
| `Summarize warnings` | 133 of 865 (15.4%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 99 of 865 (11.4%) |
| `Additional PROD image tests / Test examples of PROD image building` | 93 of 865 (10.8%) |
| `Additional PROD image tests / XCom object storage backend tests with PROD image / XCom object storage backend e2e test` | 77 of 865 (8.9%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 74 of 865 (8.6%) |
| `Additional PROD image tests / Docker Compose quick start with PROD image verifying` | 73 of 865 (8.4%) |
| `Additional PROD image tests / Java SDK e2e tests with PROD image / Java SDK e2e test` | 61 of 865 (7.1%) |
| `CI image checks / Publish documentation and validate versions` | 60 of 865 (6.9%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 60 of 865 (6.9%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `CI image checks / Static checks` | 107 | 77 (72%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 47 | 31 (66%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 35 | 29 (83%) |
| `Generate constraints / Generate constraints for 3.10 on linux/amd64` | 34 | 28 (82%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 29 | 25 (86%) |
| `Build CI images / Build CI linux/amd64 image 3.11` | 22 | 17 (77%) |
| `Additional PROD image tests / Firefox UI e2e tests with PROD image / Firefox UI e2e tests` | 29 | 16 (55%) |
| `CI image checks / Build documentation` | 26 | 16 (62%) |
| `Provider distributions tests / Compat 2.11.1:P3.11:-amazon,celer...standard` | 19 | 15 (79%) |
| `Provider distributions tests / Providers wheel tests` | 16 | 15 (94%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 15.8 |
| Typical wait removed | 1.0 h |

The extra cost is unclear, because three ways to estimate it differ too much.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
