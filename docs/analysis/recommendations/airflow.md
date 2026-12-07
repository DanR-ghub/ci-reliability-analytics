# Airflow

Pull request runs of [apache/airflow](https://github.com/apache/airflow) from September 28 to November 29, 2026.

## What to do

- **Check the failure before a second rerun.** 5 of 30 second reruns succeeded, compared with 234 of 370 first ones.

## Do reruns help?

| Measure | Result |
| --- | ---: |
| Workflow runs | 13,904 |
| Failed runs | 2,328 |
| Failed runs that were rerun | 370 of 2,328 (15.9%) |
| Turned green after a rerun | 242 of 370 (65.4%, 60.4–70.1%) |
| First rerun succeeded | 234 of 370 (63.2%, 58.2–68.0%) |
| Second rerun succeeded | 5 of 30 (16.7%, 7.3–33.6%) |
| Green after a person reran it | 149 of 243 (61.3%) |
| Green after a bot reran it | 93 of 127 (73.2%) |
| Typical time to green | 48 min |
| Middle half of runs | 28 min – 2.1 h |
| Typical wait before the successful rerun | 10 min |
| Typical length of that rerun | 25 min |

The ranges are 95% intervals.

## What do reruns cost?

These are list prices for the last 56 days, and not what the project paid.

| Measure | Result |
| --- | ---: |
| Reruns | 378 |
| Job hours at GitHub prices | 312 |
| Job hours on the project's own machines | 425 |
| Estimated cost | $117 |
| Cost per run that turned green | $0.54 |

## Which jobs start again most often?

| Job | Partial reruns that included it |
| --- | ---: |
| `CI image checks / Static checks` | 59 of 407 (14.5%) |
| `Additional PROD image tests / Test examples of PROD image building` | 57 of 407 (14.0%) |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 56 of 407 (13.8%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 48 of 407 (11.8%) |
| `CI image checks / Build documentation` | 42 of 407 (10.3%) |
| `Build PROD images / Build PROD Regular image 3.11` | 40 of 407 (9.8%) |
| `CI image checks / Publish documentation and validate versions` | 39 of 407 (9.6%) |
| `Additional PROD image tests / XCom object storage backend tests with PROD image / XCom object storage backend e2e test` | 38 of 407 (9.3%) |
| `Additional PROD image tests / Docker Compose quick start with PROD image verifying` | 37 of 407 (9.1%) |
| `Additional PROD image tests / Java SDK e2e tests with PROD image / Java SDK e2e test` | 33 of 407 (8.1%) |

## Which jobs fail at random?

These jobs failed and then passed in a rerun of the same commit.

| Job | Failed and ran again | Then passed |
| --- | ---: | ---: |
| `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 35 | 29 (83%) |
| `CI image checks / Static checks` | 34 | 26 (76%) |
| `Build CI images / Build CI linux/amd64 image 3.11` | 21 | 16 (76%) |
| `CI image checks / Build documentation` | 26 | 16 (62%) |
| `Provider distributions tests / Compat 2.11.1:P3.11:-amazon,celer...standard` | 19 | 15 (79%) |
| `Additional PROD image tests / WebKit UI e2e tests with PROD image / WebKit UI e2e tests` | 19 | 14 (74%) |
| `Provider distributions tests / Compat 3.2.2:P3.11:-amazon,celer...standard` | 14 | 14 (100%) |
| `Provider distributions tests / Compat 3.3.2:P3.11:-amazon,celer...standard` | 13 | 13 (100%) |
| `Additional PROD image tests / Test e2e integration tests with PROD image / Regular e2e test` | 12 | 11 (92%) |
| `Provider distributions tests / Compat 3.1.8:P3.11:-amazon,celer...standard` | 11 | 11 (100%) |

## Would automatic reruns pay off?

This compares one automatic rerun after every failure with what people did.

| Measure | Result |
| --- | ---: |
| Runs green sooner per week | 15.8 |
| Typical wait removed | 45 min |

The extra cost is unclear, because three ways to estimate it differ too much.

The [study results](../rerun-study-results.md) compare all projects, and the [protocol](../rerun-study-protocol.md) explains how I calculated the numbers.
