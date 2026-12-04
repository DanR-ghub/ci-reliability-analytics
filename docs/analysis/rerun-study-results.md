# Rerun study results

**In the seven projects with more than 100 reruns, mostly started by people, 65–88% of rerun failures turned green.** The machine time for those reruns cost at most about $1,000 per project at GitHub list prices, not counting the projects' own machines. People choose which failures to rerun, so these rates do not apply to every failure.

The study covers pull request runs from 56 days in ten projects. The [protocol](rerun-study-protocol.md) defines the measures, and [How I chose and checked the data](../../rerun_study/README.md) explains the sample.

## Do reruns help?

| Project | Failed runs | Rerun | Turned green | Recovery among reruns | 95% interval |
| --- | ---: | ---: | ---: | ---: | --- |
| Trino | 648 | 142 (21.9%) | 125 | 88.0% | 81.7–92.4% |
| CPython | 1,209 | 295 (24.4%) | 257 | 87.1% | 82.8–90.5% |
| VS Code | 4,516 | 993 (22.0%) | 834 | 84.0% | 81.6–86.1% |
| containerd | 700 | 194 (27.7%) | 161 | 83.0% | 77.1–87.6% |
| Moby | 419 | 144 (34.4%) | 116 | 80.6% | 73.3–86.2% |
| Next.js | 3,104 | 667 (21.5%) | 516 | 77.4% | 74.0–80.4% |
| Airflow | 3,425 | 359 (10.5%) | 233 | 64.9% | 59.8–69.7% |
| Netty | 508 | 33 (6.5%) | 21 | 63.6% | 46.6–77.8% |
| Angular | 927 | 41 (4.4%) | 24 | 58.5% | 43.4–72.2% |
| PyTorch | 2,769 | 717 (25.9%) | 57 | 7.9% | 6.2–10.2% |

Bots explain the low PyTorch rate. Of the 700 runs that a bot reran first, 47 turned green (6.7%). Of the 17 runs that a person reran first, 10 did. In Airflow it was the other way around: 88 of 121 runs (72.7%) after a bot, and 145 of 238 (60.9%) after a person.

Angular and Netty have fewer than 50 reruns, so their intervals are wide.

## Does a second rerun help?

The second column counts runs whose first rerun also failed and that were rerun again.

| Project | First rerun succeeded | Second rerun succeeded |
| --- | --- | --- |
| VS Code | 747 of 993 (75%, 72.4–77.8%) | 71 of 104 (68%, 58.8–76.4%) |
| Next.js | 483 of 667 (72%, 68.9–75.7%) | 22 of 55 (40%, 28.1–53.2%) |
| containerd | 135 of 194 (70%, 62.8–75.6%) | 21 of 36 (58%, 42.2–72.9%) |
| Airflow | 225 of 359 (63%, 57.6–67.5%) | 5 of 30 (17%, 7.3–33.6%) |

In Next.js and Airflow, a second rerun works much less often than the first. In VS Code the two rates are close. PyTorch is left out because bots started almost all of its first reruns and people started the second ones, so the two are not comparable. The other projects had fewer than 25 second reruns.

## How long until the run is green?

This is the time from the end of the failed run to the end of the first successful rerun. I count only runs that turned green.

| Project | Runs | Typical time to green | Middle half of runs | Wait before the successful rerun | Length of that rerun |
| --- | ---: | ---: | --- | ---: | ---: |
| Angular | 24 | 20 min | 10 min – 1 h | 11 min | 5 min |
| Next.js | 516 | 24 min | 10 min – 1.2 h | 11 min | 5 min |
| VS Code | 834 | 24 min | 14 min – 53 min | 7 min | 14 min |
| Trino | 125 | 46 min | 24 min – 2.6 h | 22 min | 18 min |
| Airflow | 233 | 48 min | 27 min – 2.2 h | 11 min | 25 min |
| PyTorch | 57 | 50 min | 28 min – 1.3 h | under 1 min | 46 min |
| CPython | 257 | 1.7 h | 34 min – 14.6 h | 1.3 h | 21 min |
| containerd | 161 | 1.9 h | 56 min – 20.2 h | 1.5 h | 29 min |
| Moby | 116 | 2.1 h | 46 min – 11.5 h | 1.6 h | 12 min |
| Netty | 21 | 5.8 h | 1.6 h – 17.7 h | 3.9 h | 36 min |

Typical values are medians. In the four slowest projects, most of the time passes before anyone starts the successful rerun. Angular and Netty have few runs, so their times are uncertain.

GitHub does not publish when an attempt ended, so these times are estimates. I use the time of the attempt's last update. For successful reruns with a job listing, it is usually one second after the last job ended. In 20 of 2,295 it differed by more than a minute. I checked 200 failed first attempts the same way, and 7 differed by more than a minute.

## What do reruns cost?

| Project | Job hours at GitHub prices | Estimated cost | Cost per run that turned green | Hours on the project's own machines |
| --- | ---: | ---: | ---: | ---: |
| Next.js | 586 | $1,042 | $2.02 | — |
| VS Code | 232 | $717 | $0.86 | 143 |
| CPython | 158 | $193 | $0.75 | — |
| Airflow | 329 | $124 | $0.53 | 399 |
| containerd | 236 | $95 | $0.59 | — |
| Moby | 233 | $85 | $0.73 | — |
| Trino | 144 | $56 | $0.45 | — |
| Netty | 26 | $26 | $1.24 | — |
| Angular | 5 | $2 | $0.08 | — |

These are list prices for 56 days of reruns after a failure, and not what the projects paid. Work on a project's own machines has no price, so VS Code and Airflow cost more than shown. I added the cost per green run after seeing the results. PyTorch is left out because it uses its own machines and I read job times for only 1,000 of its 10,000 sampled runs.

## Which jobs start again most often?

| Project | Job | Partial reruns that included it |
| --- | --- | ---: |
| containerd | `E2E / Kubernetes Node` | 100 of 246 (41%) |
| Moby | `test (amd64, graphdriver) / docker-py` | 55 of 164 (34%) |
| VS Code | `Linux / Electron-Smoke` | 223 of 1,112 (20%) |
| Trino | `test (testing/trino-tests)` | 30 of 153 (20%) |
| CPython | `Sanitizers / ASan` | 50 of 311 (16%) |
| Airflow | `CI image checks / Static checks` | 57 of 396 (14%) |
| Next.js | `test cargo unit / build` | 95 of 738 (13%) |

I chose after seeing the list to leave out jobs with a median under one minute. They mostly collect the results of other jobs and start again every time. Projects with fewer than 100 partial reruns are not shown.

## Rebuild the results

```console
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
```
