# Rerun study results

**In the nine projects where people start most reruns, 58–88% of rerun failures turned green.** The machine time for 56 days of reruns cost at most about $1,000 per project at GitHub list prices, not counting the projects' own machines. People choose which failures to rerun, so these rates do not apply to every failure.

The study covers pull request runs from ten projects. The tables below describe the original window of 56 days, or 41 weeks for Angular and Netty, which rerun fewer runs. The [protocol](rerun-study-protocol.md) defines the measures, and [How I chose and checked the data](../../rerun_study/README.md) explains the sample.

> **I changed the recommendation rules on December 8, 2026.** Some recommended jobs no longer failed at random, the shards of one job split its random failures, and a project got only its first job. The recommendations of nine projects changed, and every project has one again. [New recommendation rules](#new-recommendation-rules)

> **I added the runs from June 1 on December 7, 2026.** The recovery stayed within 10 percentage points in every project, and four recommendations changed. [Runs from June 1](#runs-from-june-1)

> **I corrected an error in my data on December 4, 2026.** A quarter of the runs I had counted as failed never started a single job. The rerun rates were too low, and the recovery rates did not change. [What happened](#a-quarter-of-the-failed-runs-never-started)

> **I corrected another error on December 5, 2026.** 571 PyTorch runs that I had counted as failed were stopped on purpose by a job that checks whether a pull request asked for no CI. The PyTorch recovery rose from 7.9% to 30.1%, and its recommendation to limit the reruns that bots start no longer holds. [What happened](#pytorch-runs-that-asked-for-no-ci)

## What should each project do?

This table and the project pages use all the data and are rebuilt every week ([Weekly data refresh](../data-refresh.md)). The rest of this page describes the original window up to November 22, 2026, and [Runs from June 1](#runs-from-june-1) compares it with all the data.

| Project | Recommendation | Why |
| --- | --- | --- |
| [Airflow](recommendations/airflow.md) | Find the tests that fail at random | In the last four weeks, 78 jobs failed at random 186 times. |
| [Airflow](recommendations/airflow.md) | Check the failure before a second rerun | 16 of 70 second reruns succeeded, compared with 502 of 801 first ones. |
| [Angular (Google)](recommendations/angular.md) | Fix this job first: `test` | It ran again after 130 failures and passed 78 times on the same commit, the last time on November 25. |
| [containerd](recommendations/containerd.md) | Fix this job first: `E2E / Kubernetes Node` | It ran again after 133 failures and passed 121 times on the same commit, the last time on November 27. |
| [containerd](recommendations/containerd.md) | Then fix this job: `Windows Integration (windows-2022, cgroupfs)` | It ran again after 124 failures and passed 112 times on the same commit, the last time on November 28. |
| [containerd](recommendations/containerd.md) | Rerun the failed jobs once, automatically | People typically wait 1.5 hours to rerun. Removing the wait costs about $1.80 per run. |
| [CPython](recommendations/cpython.md) | Fix this job first: `macOS / build and test (macos-26-intel)` | It ran again after 139 failures and passed 132 times on the same commit, the last time on November 26. |
| [CPython](recommendations/cpython.md) | Then fix this job: `Sanitizers / TSan (free-threading)` | It ran again after 157 failures and passed 131 times on the same commit, the last time on November 24. |
| [CPython](recommendations/cpython.md) | Check the failure before a second rerun | 40 of 96 second reruns succeeded, compared with 740 of 966 first ones. |
| [Moby](recommendations/moby.md) | Find the tests that fail at random | In the last four weeks, 46 jobs failed at random 101 times. |
| [Moby](recommendations/moby.md) | Rerun the failed jobs once, automatically | People typically wait 1.7 hours to rerun. Removing the wait costs about $1.56 per run. |
| [Netty](recommendations/netty.md) | Find the tests that fail at random | In the last four weeks, 16 jobs failed at random 32 times. |
| [Next.js](recommendations/next.js.md) | Fix these jobs first: `test prod / build`, `test dev / build`, `test turbopack dev / build`, `test turbopack production / build` | Together, their shards ran again after 3,938 failures and passed 2,982 times on the same commit. |
| [Next.js](recommendations/next.js.md) | Check the failure before a second rerun | 101 of 286 second reruns succeeded, compared with 1,658 of 2,349 first ones. |
| [PyTorch (Meta)](recommendations/pytorch.md) | Find the tests that fail at random | In the last four weeks, 32 jobs failed at random 68 times. |
| [PyTorch (Meta)](recommendations/pytorch.md) | Limit the reruns that bots start | 265 of 369 reruns that a bot started failed again, and took 594 job hours. |
| [Trino](recommendations/trino.md) | Find the tests that fail at random | In the last four weeks, 27 jobs failed at random 81 times. |
| [Trino](recommendations/trino.md) | Check the failure before a second rerun | 30 of 48 second reruns succeeded, compared with 527 of 650 first ones. |
| [VS Code (Microsoft)](recommendations/vscode.md) | Fix this job first: `Linux / Electron-Smoke (all shards)` | It ran again after 457 failures and passed 383 times on the same commit, the last time on November 29. |

Each project has its own page with all of its numbers. The same [rules](rerun-study-protocol.md#recommendations) apply to every project, and each recommendation needs at least 25 cases behind it.

## Do reruns help?

| Project | Failed runs | Rerun | Turned green | Recovery among reruns | 95% interval |
| --- | ---: | ---: | ---: | ---: | --- |
| Trino | 644 | 142 (22.0%) | 125 | 88.0% | 81.7–92.4% |
| CPython | 1,163 | 295 (25.4%) | 257 | 87.1% | 82.8–90.5% |
| VS Code | 2,856 | 993 (34.8%) | 834 | 84.0% | 81.6–86.1% |
| containerd | 699 | 194 (27.8%) | 161 | 83.0% | 77.1–87.6% |
| Moby | 371 | 144 (38.8%) | 116 | 80.6% | 73.3–86.2% |
| Next.js | 2,421 | 667 (27.6%) | 516 | 77.4% | 74.0–80.4% |
| Airflow | 2,253 | 359 (15.9%) | 233 | 64.9% | 59.8–69.7% |
| Netty | 1,710 | 272 (15.9%) | 174 | 64.0% | 58.1–69.4% |
| Angular | 2,317 | 194 (8.4%) | 112 | 57.7% | 50.7–64.5% |
| PyTorch | 1,087 | 146 (13.4%) | 44 | 30.1% | 23.3–38.0% |

Bots explain most of the low PyTorch rate. Of the 129 runs that a bot reran first, 34 turned green (26.4%). Of the 17 runs that a person reran first, 10 did. In Airflow it was the other way around: 88 of 121 runs (72.7%) after a bot, and 145 of 238 (60.9%) after a person.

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

In Next.js and Airflow, a second rerun works much less often than the first. In VS Code, Netty, and Angular the two rates are close. The other projects had fewer than 25 second reruns.

## How long until the run is green?

This is the time from the end of the failed run to the end of the first successful rerun. I count only runs that turned green.

| Project | Runs | Typical time to green | Middle half of runs | Wait before the successful rerun | Length of that rerun |
| --- | ---: | ---: | --- | ---: | ---: |
| Next.js | 516 | 24 min | 10 min – 1.2 h | 11 min | 5 min |
| VS Code | 834 | 24 min | 14 min – 53 min | 7 min | 14 min |
| Angular | 112 | 31 min | 11 min – 2.2 h | 22 min | 6 min |
| PyTorch | 44 | 41 min | 25 min – 59 min | under 1 min | 33 min |
| Trino | 125 | 46 min | 24 min – 2.6 h | 22 min | 18 min |
| Airflow | 233 | 48 min | 27 min – 2.2 h | 11 min | 25 min |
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
| Angular | 5 | $2 | $0.08 | — |
| PyTorch (sample) | 4 | $2 | $0.03 | 854 |

These are list prices for the last 56 days of reruns after a failure in each project, and not what the projects paid. Work on a project's own machines has no price, so PyTorch, VS Code, and Airflow cost more than shown. I added the cost per green run after seeing the results.

PyTorch runs almost all of its jobs on its own machines. Its numbers cover a random sample of 10,000 of its 31,902 runs, so the full hours and cost are about three times higher.

## Which jobs start again most often?

| Project | Job | Partial reruns that included it |
| --- | --- | ---: |
| Angular | `test` | 159 of 232 (69%) |
| PyTorch | `linux-jammy-cuda13.2-cudnn9-py3.10-clang20 / build` | 62 of 147 (42%) |
| containerd | `E2E / Kubernetes Node` | 100 of 246 (41%) |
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

In PyTorch, few failed runs were rerun, so its counts are small. They also come from a sample.

"At random" does not mean that the tests are unstable. I read the logs of 16 random cases of `Compile & Hygiene` in VS Code, and the code was not the cause in any of them. In 11, the system killed a process with exit code 137, which usually means that the machine ran out of memory. In the other 5, a download or an installation failed.

The report also shows how many failures passed when the job ran again, from 35% in PyTorch to 91% in CPython. I added this comparison after seeing the results.

The [protocol](rerun-study-protocol.md#jobs-that-fail-at-random) lists what the definition misses and what it counts by mistake. I left out jobs with a median under one minute, because they mostly collect the results of other jobs.

## Can the failure tell if a rerun will help?

**Not well enough to decide by it.** I trained a model for each project on which jobs failed, how many failed, and how long they ran. It learned from the first 70% of the runs, and I tested it on the last 30%. The simple rule gives every run the earlier recovery rate of its project.

The table shows the average error of the predicted chances (Brier score). Lower is better, and a positive difference means that the model was better.

| Project | Test runs | Simple rule | Model | Difference (95% interval) | AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| PyTorch | 44 | 0.350 | 0.277 | +0.073 (−0.005 to +0.149) | 0.60 |
| Angular | 59 | 0.247 | 0.206 | +0.041 (+0.010 to +0.071) | 0.68 |
| Netty | 82 | 0.244 | 0.236 | +0.008 (−0.031 to +0.046) | 0.60 |
| VS Code | 298 | 0.126 | 0.119 | +0.007 (−0.001 to +0.016) | 0.69 |
| Trino | 43 | 0.042 | 0.035 | +0.007 (+0.002 to +0.011) |  |
| Next.js | 201 | 0.174 | 0.169 | +0.005 (−0.025 to +0.032) | 0.73 |
| Airflow | 108 | 0.214 | 0.220 | −0.006 (−0.036 to +0.021) | 0.55 |
| Moby | 44 | 0.194 | 0.207 | −0.013 (−0.060 to +0.024) | 0.74 |
| containerd | 59 | 0.203 | 0.231 | −0.028 (−0.080 to +0.024) | 0.48 |
| CPython | 89 | 0.117 | 0.149 | −0.033 (−0.072 to +0.005) | 0.54 |
| **All projects** | 1,027 | 0.174 | 0.170 | +0.004 (−0.006 to +0.014) |  |

- **Overall, the model is not better than the simple rule.** The interval for all projects includes zero.
- **It helps in Angular.** The model gave 14 of the 59 reruns a chance below 50%, and 12 of those did not turn green. In Trino the gain is clear but small, because almost all reruns there end the same way. In PyTorch the gain is larger, but it rests on 44 test runs and the interval includes zero.
- **It is not safe for skipping reruns.** Outside PyTorch, the model would have skipped 85 reruns, and 39 of them turned green. In PyTorch it would have skipped 34 of the 44, and 19 of those turned green.

AUC is the chance that the model ranks a run that turned green above one that did not. 0.5 is a coin toss. I left it blank for projects with fewer than 10 test runs of either kind.

I tested one model with default settings and did not change it after seeing the results. It covers only failures that someone chose to rerun. The [protocol](rerun-study-protocol.md#predicting-whether-a-rerun-helps) has the full rules.

## Do automatic reruns pay off?

**Most clearly in Moby and containerd.** There, a failed run typically waits more than an hour before someone reruns it. Rerunning the failed jobs automatically would remove that wait for less than $2 per run, even if none of the failures that nobody reran would pass.

The table compares one automatic rerun after every failure with what people did. The last three columns show the cost for each run that turns green sooner, or only because of the automatic rerun. They depend on how often the failures that nobody reran would pass, compared with the ones people reran.

| Project | Runs green sooner per week | Typical wait removed | Extra job hours per week | Extra cost per week | Never pass | Half as often | As often |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Netty | 3.7 | 2.3 h | 43 | $39 | $11 | $2.88 | $1.66 |
| Moby | 13 | 1.5 h | 63 | $23 | $1.81 | $1.01 | $0.70 |
| containerd | 17 | 1.1 h | 57 | $23 | $1.36 | $0.59 | $0.38 |
| CPython | 30 | 1.0 h | 131 | $167 | $5.48 | $2.22 | $1.39 |
| Airflow | 17 | 46 min | unclear | unclear | — | — | — |
| Trino | 15 | 18 min | 51 | $20 | $1.40 | $0.51 | $0.31 |
| Angular | 2.4 | 18 min | 7 | $2.40 | $1.01 | $0.16 | $0.08 |
| Next.js | 60 | 11 min | 325 | $581 | $9.62 | $4.16 | $2.65 |
| VS Code | 91 | 5 min | 142 | $202 | $2.21 | $1.13 | $0.76 |

- **VS Code and Next.js** gain little. People there already rerun within minutes, and the extra reruns would cost more than $200 and $500 a week.
- **Netty** has the longest wait, but only four runs a week would turn green sooner.
- **Airflow** has no cost, because the data is not enough. Three ways to estimate the extra job time give between 350 and 1,350 hours a week.
- **PyTorch** is missing, because bots already start almost all of its reruns.

The wait includes nights and weekends, so it is not working time. The extra job time is an estimate from a random sample of 150 failures per project. The costs are list prices and leave out the projects' own machines. The [protocol](rerun-study-protocol.md#do-automatic-reruns-pay-off) has the full rules.

## Runs from June 1

The original window covers September 28 to November 22, 2026, July 27 to September 20 for PyTorch, and from February 9 for Angular and Netty. On December 7, 2026, I added the weeks from June 1 for every project except Angular and Netty. I fixed the comparisons below in [#78](https://github.com/DanR-ghub/ci-reliability-analytics/issues/78#issuecomment-7456087927) before reading the new weeks: a difference counts if both periods have at least 25 runs behind it, the 95% Newcombe interval of the difference excludes zero, and the difference is at least 10 percentage points. [`compare_periods.py`](../../rerun_study/compare_periods.py) calculates them. In these comparisons, Angular and Netty also use the 56 days from September 28.

**The main results.**

| Project | Failed runs, original | Rerun rate, original | Recovery, original | Failed runs, all | Rerun rate, all | Recovery, all |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| containerd | 699 | 27.8% | 83.0% | 2,130 | 26.5% | 89.4% |
| Moby | 371 | 38.8% | 80.6% | 1,262 | 42.3% | 86.5% |
| Trino | 644 | 22.0% | 88.0% | 2,711 | 23.3% | 85.9% |
| CPython | 1,163 | 25.4% | 87.1% | 3,641 | 25.9% | 82.9% |
| VS Code | 2,856 | 34.8% | 84.0% | 7,643 | 34.8% | 82.4% |
| Next.js | 2,421 | 27.6% | 77.4% | 8,406 | 26.9% | 77.1% |
| Airflow | 2,253 | 15.9% | 64.9% | 7,049 | 11.2% | 65.3% |
| Netty | 1,710 | 15.9% | 64.0% | 1,710 | 15.9% | 64.0% |
| Angular | 2,317 | 8.4% | 57.7% | 2,317 | 8.4% | 57.7% |
| PyTorch | 1,087 | 13.4% | 30.1% | 2,327 | 18.4% | 34.0% |

The original columns of Angular and Netty cover their 41 weeks, so they do not change. In the nine projects where people start most reruns, 58–89% of rerun failures turned green, against 58–88% in the original window.

**Is the recovery stable?** Yes. No project changed by the rule. The largest differences between the new weeks and the original window were containerd, +9.7 percentage points (95% interval +4.2 to +16.1), Moby, +8.2 (+1.5 to +15.9), and CPython, −6.1 (−10.7 to −0.9). Their intervals exclude zero, but the differences are under 10 points.

**Do the summer months differ?** June to August against the original window. PyTorch is left out, because its original window covers most of the summer.

- The rerun rate did not change in any project. The largest differences were Airflow, −7.1 points, and Netty, +6.4.
- The recovery changed in one project. In containerd, 93.4% of rerun failures turned green from June to August (283 of 303), against 83.0% in the original window (161 of 194), +10.4 points (+4.7 to +16.8). Its recovery was 92–96% in every month from June to August, 89% in September and October, and 74% in November, which was not complete yet. So the original window falls in its weaker months.

**Are the jobs that fail at random the same?** Only in Angular, Moby, and Trino is the same job first in the new weeks and in the original window. In VS Code, the first job changes from month to month: from June to November, five different jobs came first.

**Do the recommendations change?** Four do, by the same rules:

| Project | Original window | All the data |
| --- | --- | --- |
| VS Code | Fix `Compile & Hygiene` first | Fix `Windows / Electron` first |
| CPython | Fix `Sanitizers / ASan` first | Fix `Sanitizers / TSan (free-threading)` first, and check the failure before a second rerun |
| Trino | Fix `test (testing/trino-tests)` first | Check the failure before a second rerun. The job has 8.1% of the random failures, under the 10% the rule needs. |
| Moby | Fix `test (amd64, graphdriver) / docker-py` first, and rerun the failed jobs once, automatically | Only the automatic rerun. The job has 9.7% of the random failures. |

The other six recommendations stay the same.

**New problems in the data.** GitHub listed every new week completely. Of the 29,533 new runs that GitHub reports as failed, 4,485 never started a job, and they do not count as failed runs, as in the original window. No new run was stopped by a CI gate, because the PyTorch gate started on September 15. 11 new runs are left out by the eligibility rules, for example because they had not finished when I read them.

Ten projects mean ten comparisons for each question, and I did not adjust the threshold for that. The new weeks also give more months for the [trend over time](trends-over-time.md#notes-on-larger-changes), where eight projects had a change between two months that chance does not explain.

## A quarter of the failed runs never started

**What I missed.** GitHub reports a run as `failure` even if no job ever started in it. GitHub closed 73% of these runs 30 days after they were created. In the list of runs they look the same as a broken build. I counted them as failed runs, although there was nothing to fix and nothing to rerun.

**How I found it.** For the automatic reruns, I read the jobs of a random sample of the failures that nobody reran. Many of them had no jobs. I had only read the jobs of rerun failures before, and those always have some.

**What I did.** I checked all 21,704 runs that GitHub reports as failed and took out the 5,611 without jobs. They still count as workflow runs. In 5,812 runs I could compare the check with the job lists I already had, and it was right every time.

| Project | Failed runs before | Failed runs now | Rerun rate before | Rerun rate now |
| --- | ---: | ---: | ---: | ---: |
| PyTorch | 2,769 | 1,658 | 25.9% | 43.2% |
| VS Code | 4,516 | 2,856 | 22.0% | 34.8% |
| Airflow | 3,425 | 2,253 | 10.5% | 15.9% |
| Angular | 3,093 | 2,317 | 6.3% | 8.4% |
| Next.js | 3,104 | 2,421 | 21.5% | 27.6% |
| Moby | 419 | 371 | 34.4% | 38.8% |
| Netty | 1,820 | 1,710 | 14.9% | 15.9% |
| CPython | 1,209 | 1,163 | 24.4% | 25.4% |
| Trino | 648 | 644 | 21.9% | 22.0% |
| containerd | 700 | 699 | 27.7% | 27.8% |

Recovery among reruns, waiting times, costs, and random failures did not change, because they use only failures that were rerun.

## PyTorch runs that asked for no CI

**What I missed.** Since September 15, 2026, a pull request in PyTorch can ask for no CI by starting its title with `[no-ci]` ([commit](https://github.com/pytorch/pytorch/commit/85970e853dc44c5e24d787c4486540f196c5093a)). The job `runner-determinator` then fails on purpose, so that no other job starts, and GitHub reports the run as `failure`. pytorch-bot reran most of these runs, and they failed again in the same job. I counted them as failed runs that bots reran in vain.

**How I found it.** The PyTorch trend over time jumped in September, and I looked for the cause in the workflow history ([Results over time](trends-over-time.md)). In almost all September reruns, only this job had failed.

**What I did.** The seed [`ci_gates.csv`](../../dbt/seeds/ci_gates.csv) lists the jobs that stop CI on purpose, with the time the project started to use them that way and a link to the change. A failed run counts as failed only if at least one other job failed in its first attempt, so 571 runs no longer count. They still count as workflow runs. The job also failed in 4 runs before the change, and those still count.

| PyTorch | Before | Now |
| --- | ---: | ---: |
| Failed runs | 1,658 | 1,087 |
| Failed runs that were rerun | 717 (43.2%) | 146 (13.4%) |
| Turned green | 57 | 44 |
| Recovery among reruns | 7.9% (6.2–10.2%) | 30.1% (23.3–38.0%) |
| Green after a bot reran it | 47 of 700 | 34 of 129 |

The PyTorch recommendation to limit the reruns that bots start came from these runs, and it is gone. The other projects have no such job: their short jobs that fail with nothing else only collect the results of other jobs, which fail at the same time.

The rule has two limits. I know the failed jobs only of the failed runs that were rerun and of a random sample of 150 others per project, and none of the 150 PyTorch runs failed in this job alone. The job also fails if it cannot read the title of the pull request three times in a row, and the logs that would tell the two cases apart are gone.

## New recommendation rules

**What I found.** On December 8, 2026, I checked every recommendation against the newest weeks.

- VS Code changed its pull request checks at the end of October. `Windows / Electron` and `macOS / Electron` last appear in the data on November 3 and 10, so the recommendation named a job that no longer runs. The Netty job had not failed at random since October 31, and the PyTorch distributed tests failed at random almost only in July, 115 of 118 times.
- Some projects split a job into shards, such as `test prod (1/10)` to `(10/10)` in Next.js. The random failures of the job are spread over its shards, so no shard reached 10%.
- The rule named only the job with the most random failures. In CPython, the first two had 132 and 131.

**What I changed.** The [rules](rerun-study-protocol.md#recommendations) now count the shards of a job as one job and name every job with at least 10% of the random failures. A job must still fail at random: its last four weeks need at least half the random failures of an average four weeks. A project page names the jobs that this check leaves out.

**Bots in PyTorch.** A bot reruns the failed jobs of most failed PyTorch runs within seconds. 265 of 369 of these reruns failed again, so 28% succeeded (24–33%), and under 50% in every month from June to September. The failed ones took 594 job hours in the sample. None of these runs was stopped on purpose by `[no-ci]`, which [I left out on December 5](#pytorch-runs-that-asked-for-no-ci). The old rule needed fewer than 10% of the runs to turn green after a bot reran them. The new one asks whether most reruns that bots start fail again. People choose which failures to rerun, while the bot reruns them all, so I do not compare the bot with people.

**Random failures spread over many jobs.** With the stricter rule for jobs, Netty had no recommendation. Its jobs still failed at random 32 times in the last four weeks, but 16 jobs shared them, and none of the jobs failed at random often enough to fix it first. Airflow, Moby, PyTorch, and Trino are in the same position. A new rule asks these projects to find the tests that fail at random, when their jobs failed at random at least 25 times in the last four weeks. A project with a job to fix does not get it, because fixing that job comes first.

| Project | Before | Now |
| --- | --- | --- |
| containerd | Fix `E2E / Kubernetes Node` first, and rerun the failed jobs once, automatically | Also fix `Windows Integration (windows-2022, cgroupfs)` |
| CPython | Fix `macOS / build and test (macos-26-intel)` first, and check the failure before a second rerun | Also fix `Sanitizers / TSan (free-threading)` |
| Next.js | Check the failure before a second rerun | Also fix `test prod`, `test dev`, `test turbopack dev`, and `test turbopack production`, with all their shards |
| VS Code | Fix `Windows / Electron` first | Fix `Linux / Electron-Smoke` first, with all its shards |
| Netty | Fix `windows-x86_64-java11-boringssl` first | Find the tests that fail at random. The job did not fail at random in the last four weeks. |
| PyTorch | None | Find the tests that fail at random, and limit the reruns that bots start |
| Airflow | Check the failure before a second rerun | Also find the tests that fail at random |
| Moby | Rerun the failed jobs once, automatically | Also find the tests that fail at random |
| Trino | Check the failure before a second rerun | Also find the tests that fail at random |

The recommendation of Angular stays the same.

## Rebuild the results

```console
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
python scripts/write_project_pages.py data/local/rerun-study.duckdb
python rerun_study/predict_reruns.py
```
