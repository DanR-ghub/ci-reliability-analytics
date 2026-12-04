# Rerun study results

**In the nine projects where people start most reruns, 58–88% of rerun failures turned green.** The machine time for 56 days of reruns cost at most about $1,000 per project at GitHub list prices, not counting the projects' own machines. People choose which failures to rerun, so these rates do not apply to every failure.

The study covers pull request runs from ten projects. The period is 56 days, or 41 weeks for Angular and Netty, which rerun fewer runs. The [protocol](rerun-study-protocol.md) defines the measures, and [How I chose and checked the data](../../rerun_study/README.md) explains the sample.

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
| Netty | 1,820 | 272 (14.9%) | 174 | 64.0% | 58.1–69.4% |
| Angular | 3,093 | 194 (6.3%) | 112 | 57.7% | 50.7–64.5% |
| PyTorch | 2,769 | 717 (25.9%) | 57 | 7.9% | 6.2–10.2% |

Bots explain the low PyTorch rate. Of the 700 runs that a bot reran first, 47 turned green (6.7%). Of the 17 runs that a person reran first, 10 did. In Airflow it was the other way around: 88 of 121 runs (72.7%) after a bot, and 145 of 238 (60.9%) after a person.

With only 56 days, Angular had 41 reruns and Netty 33. Their rates were 58.5% and 63.6%, almost the same as now, but the intervals were about twice as wide.

## Does a second rerun help?

The second column counts runs whose first rerun also failed and that were rerun again.

| Project | First rerun succeeded | Second rerun succeeded |
| --- | --- | --- |
| VS Code | 747 of 993 (75%, 72.4–77.8%) | 71 of 104 (68%, 58.8–76.4%) |
| Next.js | 483 of 667 (72%, 68.9–75.7%) | 22 of 55 (40%, 28.1–53.2%) |
| containerd | 135 of 194 (70%, 62.8–75.6%) | 21 of 36 (58%, 42.2–72.9%) |
| Airflow | 225 of 359 (63%, 57.6–67.5%) | 5 of 30 (17%, 7.3–33.6%) |
| Netty | 154 of 272 (57%, 50.7–62.4%) | 18 of 32 (56%, 39.3–71.8%) |
| Angular | 97 of 194 (50%, 43.0–57.0%) | 14 of 31 (45%, 29.2–62.2%) |

In Next.js and Airflow, a second rerun works much less often than the first. In VS Code, Netty, and Angular the two rates are close. PyTorch is left out because bots started almost all of its first reruns and people started the second ones, so the two are not comparable. The other projects had fewer than 25 second reruns.

## How long until the run is green?

This is the time from the end of the failed run to the end of the first successful rerun. I count only runs that turned green.

| Project | Runs | Typical time to green | Middle half of runs | Wait before the successful rerun | Length of that rerun |
| --- | ---: | ---: | --- | ---: | ---: |
| Next.js | 516 | 24 min | 10 min – 1.2 h | 11 min | 5 min |
| VS Code | 834 | 24 min | 14 min – 53 min | 7 min | 14 min |
| Angular | 112 | 31 min | 11 min – 2.2 h | 22 min | 6 min |
| Trino | 125 | 46 min | 24 min – 2.6 h | 22 min | 18 min |
| Airflow | 233 | 48 min | 27 min – 2.2 h | 11 min | 25 min |
| PyTorch | 57 | 50 min | 28 min – 1.3 h | under 1 min | 46 min |
| CPython | 257 | 1.7 h | 34 min – 14.6 h | 1.3 h | 21 min |
| containerd | 161 | 1.9 h | 56 min – 20.2 h | 1.5 h | 29 min |
| Moby | 116 | 2.1 h | 46 min – 11.5 h | 1.6 h | 12 min |
| Netty | 174 | 3.8 h | 1.6 h – 13.6 h | 2.9 h | 49 min |

Typical values are medians. In the four slowest projects, most of the time passes before anyone starts the successful rerun.

GitHub does not publish when an attempt ended, so these times are estimates. I use the time of the attempt's last update. For successful reruns, it is usually one second after the last job ended. In 30 of 2,585 it differed by more than a minute. I checked 200 failed first attempts from the first 56 days the same way, and 7 differed by more than a minute.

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
| PyTorch (sample) | 6 | $9 | $0.16 | 1,700 |
| Angular | 5 | $2 | $0.08 | — |

These are list prices for the last 56 days of reruns after a failure in each project, and not what the projects paid. Work on a project's own machines has no price, so PyTorch, VS Code, and Airflow cost more than shown. I added the cost per green run after seeing the results.

PyTorch runs almost all of its jobs on its own machines. Its numbers cover a random sample of 10,000 of its 31,902 runs, so the full hours and cost are about three times higher.

## Which jobs start again most often?

| Project | Job | Partial reruns that included it |
| --- | --- | ---: |
| Angular | `test` | 159 of 232 (69%) |
| containerd | `E2E / Kubernetes Node` | 100 of 246 (41%) |
| PyTorch | `linux-jammy-cuda13.2-cudnn9-py3.10-clang20 / build` | 62 of 154 (40%) |
| Moby | `test (amd64, graphdriver) / docker-py` | 55 of 164 (34%) |
| Netty | `windows-x86_64-java11-boringssl` | 66 of 305 (22%) |
| VS Code | `Linux / Electron-Smoke` | 223 of 1,112 (20%) |
| Trino | `test (testing/trino-tests)` | 30 of 153 (20%) |
| CPython | `Sanitizers / ASan` | 50 of 311 (16%) |
| Airflow | `CI image checks / Static checks` | 57 of 396 (14%) |
| Next.js | `test cargo unit / build` | 95 of 738 (13%) |

I chose after seeing the list to leave out jobs with a median under one minute. They mostly collect the results of other jobs and start again every time.

## Which jobs fail at random?

A job failed at random if it failed and then passed in a rerun of the same commit. The table shows the job with the most such cases in each project.

| Project | Job | Failed and ran again | Then passed |
| --- | --- | ---: | ---: |
| VS Code | `Compile & Hygiene` | 131 | 107 (82%) |
| Angular | `test` | 129 | 77 (60%) |
| containerd | `E2E / Kubernetes Node` | 70 | 59 (84%) |
| Next.js | `test cargo unit / build` | 67 | 59 (88%) |
| CPython | `Sanitizers / ASan` | 47 | 44 (94%) |
| Netty | `windows-x86_64-java11-boringssl` | 54 | 40 (74%) |
| Moby | `test (amd64, graphdriver) / docker-py` | 45 | 39 (87%) |
| Airflow | `Generate constraints / Generate constraints for 3.11 on linux/amd64` | 34 | 28 (82%) |
| Trino | `test (testing/trino-tests)` | 27 | 26 (96%) |
| PyTorch | `linux-jammy-py3.10-gcc11-mobile-lightweight-dispatch-build / build` | 13 | 6 (46%) |

In PyTorch, bots start almost all reruns and few of them help, so its counts are small. They also come from a sample.

"At random" does not mean that the tests are unstable. I read the logs of 16 random cases of `Compile & Hygiene` in VS Code, and the code was not the cause in any of them. In 11, the system killed a process with exit code 137, which usually means that the machine ran out of memory. In the other 5, a download or an installation failed.

The report also shows how many failures passed when the job ran again, from 34% in PyTorch to 91% in CPython. I added this comparison after seeing the results.

The [protocol](rerun-study-protocol.md#jobs-that-fail-at-random) lists what the definition misses and what it counts by mistake. I left out jobs with a median under one minute, because they mostly collect the results of other jobs.

## Can the failure tell if a rerun will help?

**Not well enough to decide by it.** I trained a model for each project on which jobs failed, how many failed, and how long they ran. It learned from the first 70% of the runs, and I tested it on the last 30%. The simple rule gives every run the earlier recovery rate of its project.

The table shows the average error of the predicted chances (Brier score). Lower is better, and a positive difference means that the model was better.

| Project | Test runs | Simple rule | Model | Difference (95% interval) | AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Angular | 59 | 0.247 | 0.206 | +0.041 (+0.010 to +0.071) | 0.68 |
| PyTorch | 216 | 0.039 | 0.028 | +0.011 (+0.003 to +0.022) |  |
| Netty | 82 | 0.244 | 0.236 | +0.008 (−0.031 to +0.046) | 0.60 |
| VS Code | 298 | 0.126 | 0.119 | +0.007 (−0.001 to +0.016) | 0.69 |
| Trino | 43 | 0.042 | 0.035 | +0.007 (+0.002 to +0.011) |  |
| Next.js | 201 | 0.174 | 0.169 | +0.005 (−0.025 to +0.032) | 0.73 |
| Airflow | 108 | 0.214 | 0.220 | −0.006 (−0.036 to +0.021) | 0.55 |
| Moby | 44 | 0.194 | 0.207 | −0.013 (−0.060 to +0.024) | 0.74 |
| containerd | 59 | 0.203 | 0.231 | −0.028 (−0.080 to +0.024) | 0.48 |
| CPython | 89 | 0.117 | 0.149 | −0.033 (−0.072 to +0.005) | 0.54 |
| **All projects** | 1,199 | 0.143 | 0.140 | +0.003 (−0.006 to +0.011) |  |

- **Overall, the model is not better than the simple rule.** The interval for all projects includes zero.
- **It helps in Angular.** The model gave 14 of the 59 reruns a chance below 50%, and 12 of those did not turn green. In PyTorch and Trino the gain is clear but small, because almost all reruns there end the same way.
- **It is not safe for skipping reruns.** Outside PyTorch, the model would have skipped 85 reruns, and 39 of them turned green.

AUC is the chance that the model ranks a run that turned green above one that did not. 0.5 is a coin toss. I left it blank for projects with fewer than 10 test runs of either kind.

I tested one model with default settings and did not change it after seeing the results. It covers only failures that someone chose to rerun. The [protocol](rerun-study-protocol.md#predicting-whether-a-rerun-helps) has the full rules.

## Rebuild the results

```console
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
python rerun_study/predict_reruns.py
```
