# How I chose and checked the data

This folder holds the scripts behind the rerun study and the story of the data: which projects I considered, why some were dropped, and what went wrong along the way. I made every choice below before reading whether the reruns succeeded. The rules are fixed in the [study protocol](../docs/analysis/rerun-study-protocol.md).

## The scripts

All projects go through the same scripts, so they are measured the same way.

| Step | Script | What it does |
| --- | --- | --- |
| 1. Screen | [screen_projects.py](screen_projects.py) | Counts how many failed runs were rerun in a candidate project. |
| 2. Count weeks | [count_weeks.py](count_weeks.py) | Counts the runs GitHub still lists in each week, without reading any outcomes, so a window can be chosen before its results are known. |
| 3. Collect | [capture_data.py](capture_data.py) | Downloads each finished week of runs, attempts, and job times from the GitHub API, from where the newest folder of each project ends. With `--since`, it collects one earlier window instead, up to where the oldest folder starts. It resumes after an interruption and waits for the rate limit. |
| 4. Runs without jobs | [capture_unstarted_runs.py](capture_unstarted_runs.py) | Finds the failed runs in which no job ever started. Build the database with `--allow-incomplete` before and after it. |
| 5. Times | [capture_recovery_times.py](capture_recovery_times.py) | Reads when the failed and the successful attempt ended, for every run that turned green. Run it after building the database. |
| 6. Failed jobs | [capture_failed_jobs.py](capture_failed_jobs.py) | Reads which jobs failed in the first attempt of every failed run that was rerun, and of a random sample of the others. Run it after building the database. |
| 7. Causes | [capture_failure_causes.py](capture_failure_causes.py) | Reads the logs of the jobs that failed at random and keeps the cause and the names of the failed tests, not the logs. Run it after building the database with the failed jobs. |
| 8. Check | [check_data.py](check_data.py) | Flags small samples, reruns started by bots, and days without data. |
| 9. Predict | [predict_reruns.py](predict_reruns.py) | Tests whether the failure itself can tell if a rerun will help. |
| 10. Compare | [compare_periods.py](compare_periods.py) | Compares the runs from June 1 with the original window, by the rules fixed in [#78](https://github.com/DanR-ghub/ci-reliability-analytics/issues/78#issuecomment-7456087927) before reading them. |
| 11. Test the adjustment | [check_comparisons.py](check_comparisons.py) | Tests the [adjustment for many comparisons](../docs/analysis/rerun-study-protocol.md#many-comparisons) on invented results, where I know what is true. |
| 12. Adjust | [adjust_comparisons.py](adjust_comparisons.py) | Compares the shares of projects, months, and reruns, adjusts each family of comparisons, and writes [rate_comparisons.csv](../dbt/seeds/rate_comparisons.csv). The method is in [compare_rates.py](compare_rates.py), and [comparison_weeks.py](comparison_weeks.py) reads the weeks for both scripts. |
| 13. Compare with another study | [recount_huang_lin.py](recount_huang_lin.py) | Counts the reruns in the [published data of Huang and Lin](https://github.com/jiangnanpro/Reruns-of-GHA-workflow) again, only for the runs whose first attempt failed. It needs their file, which is not in this repository ([what I found](../docs/analysis/rerun-study-protocol.md#comparison-with-other-studies)). |

```console
python rerun_study/screen_projects.py angular/angular:pr.yml
python rerun_study/capture_data.py angular
python scripts/write_manifest.py
python scripts/run_rerun_kpis.py --allow-incomplete --output data/local/rerun-study.duckdb
python rerun_study/capture_unstarted_runs.py
python scripts/write_manifest.py
python scripts/run_rerun_kpis.py --allow-incomplete --output data/local/rerun-study.duckdb
python rerun_study/capture_recovery_times.py
python rerun_study/capture_failed_jobs.py
python scripts/write_manifest.py
python scripts/run_rerun_kpis.py --allow-incomplete --output data/local/rerun-study.duckdb
python rerun_study/capture_failure_causes.py
python scripts/write_manifest.py
python scripts/run_rerun_kpis.py --output data/local/rerun-study.duckdb
python rerun_study/check_data.py
python rerun_study/predict_reruns.py
python rerun_study/check_comparisons.py --studies 4000
python rerun_study/adjust_comparisons.py
```

To collect an earlier window, I ran `python rerun_study/capture_data.py --since 2026-06-01T00:00:00Z` and then the steps from `write_manifest.py` on. `compare_periods.py` also needs a second database, which `run_rerun_kpis.py` builds from every folder in `data/raw` except the ones that start on June 1. `adjust_comparisons.py` writes a file that dbt loads, so build the database again after it. It uses only the runs created before December 14, 2026.

The collectors write files only to the folders that do not have them yet. All of these except `run_rerun_kpis.py`, `write_manifest.py`, `check_data.py`, `predict_reruns.py`, `compare_periods.py`, `check_comparisons.py`, `adjust_comparisons.py`, and `recount_huang_lin.py` read the GitHub API. Set `GITHUB_TOKEN` to a token with read access to public repositories. [`scripts/refresh_data.py`](../scripts/refresh_data.py) runs the collection steps in this order every week, see [Weekly data refresh](../docs/data-refresh.md).

## From three projects to ten

1. **Three projects, 56 days.** The [first study](../docs/analysis/three-workflow-rerun-cohort-56d.md) covered TypeScript, Guava, and Docker Compose. Only 57 failed runs were rerun, 2 of them in Guava. One more or one fewer success would have changed the Guava rate by 50 percentage points.
2. **A control group.** I planned to compare those projects with eight Python projects. Nothing had been changed in either group, so a control group had nothing to control for. The comparison would also have kept the 57 reruns. I dropped the idea before collecting any data.
3. **More reruns per project.** I screened 40 well-known repositories over three days and kept the two with the most rerun failures in each of four language groups.
4. **Projects people know.** I screened 36 repositories from Google and Meta and added one from each. The counts from both rounds are in [screening.csv](screening.csv).
5. **More weeks for the smallest samples.** Angular and Netty had too few reruns for a useful rate, so I collected 41 weeks for them instead of 8.
6. **Every project from June 1.** With three months, the trend over time said little. I counted the runs GitHub still lists in each week before reading any outcomes, and it lists every week from June 1 completely. So the other eight projects now start on June 1, 2026 ([#78](https://github.com/DanR-ghub/ci-reliability-analytics/issues/78)).

![Rerun failures that turned green, with 95% intervals, in the first study and in the ten projects](../docs/images/larger-sample.svg)

A shorter line means a more certain rate. In the first study, the Guava rate could be anywhere from 34% to 100%.

## What stayed and what I dropped

| Project | Failed runs rerun in 56 days | Decision |
| --- | ---: | --- |
| VS Code | 994 | Kept |
| PyTorch | 717 | Kept. Bots start almost all of these reruns, so it is reported as automated. 571 of these runs were [stopped on purpose](../docs/analysis/rerun-study-results.md#pytorch-runs-that-asked-for-no-ci) and no longer count, which leaves 146. |
| Next.js | 667 | Kept |
| Airflow | 359 | Kept. Bot reruns are reported separately. |
| CPython | 295 | Kept |
| containerd | 194 | Kept |
| Moby | 144 | Kept |
| Trino | 142 | Kept |
| Angular | 41 | Kept as the Google project. I later extended its period to 41 weeks, which gives 194. |
| Netty | 33 | Kept. I later extended its period to 41 weeks, which gives 272. |
| Angular CLI | 8 | Dropped. Too few reruns to say anything. |
| Protocol Buffers, Puppeteer | 55 and 42 | Dropped. Angular has a similar count and more readers know it. |
| TypeScript, Guava, Docker Compose | 57 in total | Replaced. They remain as the first study. |

PyTorch had 31,902 runs in its window. The count comes from a random sample of 10,000. From June 1 to July 26 it had 19,734 more, and I drew a sample of the same share, 6,186 runs. One VS Code run was later excluded by the eligibility rules, so the [results](../docs/analysis/rerun-study-results.md) count 993.

## Problems I found in the data

| What I noticed | Why it matters | What I did |
| --- | --- | --- |
| Angular CLI had 9 rerun failures in the three screening days and 8 in the whole 56-day window. | A few busy days can make a project look much better than it is. | Compared the other Google candidates over the full window. |
| PyTorch had almost no runs from October 2 to 21 and from October 31 to November 18. The few that remained had been updated later. | Those leftovers are mostly runs that someone came back to. They would distort the rerun rate. | Used the nearest complete 56 days for PyTorch. |
| Bots start 700 of the 717 PyTorch reruns (129 of the 146 that still count) and 123 of the 359 Airflow reruns. | A bot reruns by rule. A person reruns when a failure looks suspicious. | Recorded who started each rerun and report the two separately. |
| Many reruns follow `action_required`, where a maintainer had to approve the run first. | Nothing had failed, so there was nothing to recover from. | Counted only runs whose first attempt concluded with `failure`. |
| A rerun lists jobs that were carried over from the previous attempt. | Adding them up would count the same machine time twice. | Counted only jobs that started during the rerun. |
| GitHub returned server errors for long job lists. | Skipping them would drop the largest test suites. | Read the lists in smaller pages and retried. |
| The connection dropped in the middle of a response while I collected the runs from June 1. | The collection stopped, and an unread response cannot be saved. | Retry a request when the connection drops, as after a server error. |
| **A quarter of the failed runs never started a job.** GitHub closed most of them after 30 days and reports them as `failure`. I noticed it only after publishing the first results. | Nothing ran in them, so they are not real failures. They made the rerun rates too low. | Checked every failed run and [corrected the results](../docs/analysis/rerun-study-results.md#a-quarter-of-the-failed-runs-never-started). |
| A GitHub search returns at most 1,000 runs. | Busy projects would be cut off without a warning. | Split the window until each part fits. |
