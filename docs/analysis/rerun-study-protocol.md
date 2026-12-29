# Rerun study protocol

When a CI run on a pull request fails, how often does a rerun turn it green, and how does that differ between projects? I fix the sample and the measures here before collecting the data.

This study replaces the [three-workflow cohort](three-workflow-rerun-cohort-56d.md) as the main analysis. That cohort held 57 rerun failures in 56 days, 2 of them in Guava. The sample was too small to compare projects.

## Sample

I looked at pull request runs from September 15–17, 2026 in 40 well-known repositories across four language groups. Those days were outside the window that I had planned then, but they are inside the [longer windows](#window-and-eligibility) that I chose later. For each workflow I counted the failed runs that were rerun and left the rerun outcomes unread. I kept the two repositories with the highest count for a single workflow in each group.

| Group | Repository | Workflow | ID | Failed runs rerun in 3 days |
| --- | --- | --- | ---: | ---: |
| TypeScript and JavaScript | `vercel/next.js` | `build_and_test.yml` | 57419851 | 80 |
| TypeScript and JavaScript | `microsoft/vscode` | `pr.yml` | 4196599 | 49 |
| Java | `trinodb/trino` | `ci.yml` | 1077735 | 27 |
| Java | `netty/netty` | `ci-pr.yml` | 4451519 | 10 |
| Go | `moby/moby` | `test.yml` | 26704268 | 20 |
| Go | `containerd/containerd` | `ci.yml` | 962330 | 11 |
| Python | `apache/airflow` | `ci-amd.yml` | 160036866 | 17 |
| Python | `python/cpython` | `build.yml` | 6676 | 11 |
| TypeScript and JavaScript | `angular/angular` | `pr.yml` | 98951684 | 4 |
| Python | `pytorch/pytorch` | `pull.yml` | 16521569 | 778 |

I added the last two, Angular from Google and PyTorch from Meta, after screening 36 repositories from those companies on the same days. I wanted the sample to include projects that many readers know. My first Google choice, Angular CLI, had only 8 failed runs rerun in the whole window. I compared eight other Google workflows over the window and chose Angular, the best-known one with more than 40. Protocol Buffers had the most, with 55. I made these choices before reading any rerun outcomes.

The VS Code count is a minimum, because GitHub returns at most 1,000 runs per search.

The sample favors projects that rerun often. The results describe these ten workflows. Two or three workflows per group give variety and are too few to compare languages.

## Window and eligibility

Runs were triggered by `pull_request` and created in `[2026-09-28T00:00:00Z, 2026-11-23T00:00:00Z)`. Attempts count if they started before `2026-11-30T00:00:00Z`. I include every run in the window, except for PyTorch, and apply the eligibility rules of the [cohort protocol](rerun-cohort-v0.2.md#eligibility-and-observation-limits).

GitHub no longer lists most PyTorch runs created from October 2 to 21 and from October 31 to November 18. The few that remain were updated later, which makes them a biased selection. For PyTorch I use the nearest complete 56 days, `[2026-07-27T00:00:00Z, 2026-09-21T00:00:00Z)`, with attempts that started before `2026-09-28T00:00:00Z`. I draw a fixed random sample of 10,000 runs from that window. At first I read job listings for a random 1,000 of them, which was too few for a cost. On December 4, 2026, I read the listings for every rerun of a failed run in the sample.

Angular and Netty had only 41 and 33 failed runs that were rerun. On December 4, 2026, I extended their window to `[2026-02-09T00:00:00Z, 2026-11-23T00:00:00Z)`, which is every full week GitHub still lists. GitHub lists their older runs only partly. I chose the window from the run counts, before reading the new outcomes. Costs still cover the last 56 days of each project, so that they can be compared.

On December 6, 2026, I extended the other projects back to June 1, so that the trend over time covers about six months ([#78](https://github.com/DanR-ghub/ci-reliability-analytics/issues/78)). Before reading any outcome, I counted the runs GitHub still lists in each week. It lists every week from June 1 completely, so their window is now `[2026-06-01T00:00:00Z, 2026-11-23T00:00:00Z)`. Each earlier window counts attempts that started within 7 days after it ends, like every week. GitHub also lists the PyTorch runs from June 1 to July 26 completely, so I drew a random sample of the same share as before, 6,186 of its 19,734 runs. The PyTorch window is now `[2026-06-01T00:00:00Z, 2026-09-21T00:00:00Z)`. Costs then still covered the last 56 days of each project. [Cost](#cost-repeated-jobs-and-second-reruns) says how I changed that on December 7.

Before reading the new weeks, I also fixed how I would compare them with the original window ([the rules](https://github.com/DanR-ghub/ci-reliability-analytics/issues/78#issuecomment-7456087927)). A difference counts if both periods have at least 25 runs behind the share, the 95% Newcombe interval of the difference excludes zero, and the difference is at least 10 percentage points. Ten projects mean ten comparisons for each question, and these rules do not adjust the threshold for that. [Runs from June 1](rerun-study-results.md#runs-from-june-1) shows every result. On December 23, 2026, I put [adjusted values](#many-comparisons) next to the results, which stay as these rules gave them.

Bots start some of the reruns, mainly in PyTorch and Airflow. I report reruns started by people and by bots separately.

## Measures

| Measure | Numerator | Denominator |
| --- | --- | --- |
| Recovery among reruns (primary) | Failed runs with a later successful attempt | Failed runs that were rerun |
| Rerun rate | Failed runs that were rerun | Failed runs |
| Recovery after failure | Failed runs with a later successful attempt | Failed runs |

A failed run is one whose first attempt concluded with `failure` and started at least one job. I added the second condition on December 4, 2026, after [finding runs without jobs](rerun-study-results.md#a-quarter-of-the-failed-runs-never-started). On December 5, 2026, I added a third: not every failed job of the first attempt is in the seed [`ci_gates.csv`](../../dbt/seeds/ci_gates.csv) of jobs that stop CI on purpose ([PyTorch runs that asked for no CI](rerun-study-results.md#pytorch-runs-that-asked-for-no-ci)). Each Run ID counts once. I report every workflow separately with its counts and [95% intervals](#how-certain-the-rates-are). A zero denominator leaves the rate blank.

I also sum the execution time of jobs that started in rerun attempts of failed runs. I collect job listings for those attempts only. The duration rules follow the [cohort protocol](rerun-cohort-v0.2.md#job-time-and-elapsed-recovery).

## Time to green

I added this measure on December 4, 2026, after seeing the other results. It is the median time from the end of the failed first attempt to the end of the first successful rerun. I count only runs that turned green.

GitHub does not publish when an attempt ended, so I use the time of its last update. The dbt tests compare it with the end of the last job.

## Cost, repeated jobs, and second reruns

I added these measures on December 3, 2026, while the job data was still being collected and before I calculated any recovery rates.

| Question | What I calculate |
| --- | --- |
| What do reruns cost? | Minutes of each job in the sum above, rounded up per job, times the GitHub list price for its machine |
| Which jobs are rerun most often? | Share of partial reruns in which each job started again |
| Does a second rerun help? | Failed runs whose second rerun succeeded, divided by failed runs whose first rerun also failed and that were rerun again |

- **Cost** is an estimate from the [GitHub price list](https://docs.github.com/en/billing/reference/actions-runner-pricing) as of December 3, 2026. It is not what the projects paid, because GitHub provides standard machines to public repositories for free. I match each job to a price by the operating system, processor type, and core count in its machine label. Jobs on other machines, including a project's own, are reported in hours only.
  Until December 7, 2026, costs covered the last 56 days of each project. After seeing the costs, I changed the period to the last complete month of the data, the same calendar month for every project, so that the reports can name it and compare it with the months of the trend. A week belongs to the month of its Thursday, so a month has four or five weeks. With the runs up to November 29, it is November 2026. A project whose data ends earlier has no costs, so PyTorch, whose sample ends on September 20, has none. The change does not affect the recommendations, which do not use this period.
  On December 23, 2026, I found two kinds of GitHub machines, `windows-2025-vs2026` in CPython and `ubuntu-latest-8core` in Angular, that had no price and counted as the projects' own machines. With their prices, the reruns of June cost $10 more in CPython, and four months in Angular cost $4 more together. The costs of November and the recommendations did not change. A dbt test now warns about a GitHub machine without a price.
  On the same day, I changed which month a week belongs to: from the month of its Monday to the month of its Thursday, which holds most of its days, as the weeks of ISO 8601 do. With the Monday rule, November would be complete only on December 14, because its last week ran to December 6. The change moves a week into the next month when it starts on the last Monday to Wednesday of a month. It applies to the costs and to the [trend over time](trends-over-time.md). The comparisons fixed in #78 keep their own periods, so their results do not change.
- **Repeated jobs** come from reruns that kept at least one job from the previous attempt. A full rerun starts every job and says nothing about which one failed. Jobs that depend on a failed job also start again, so a high share does not prove that a job is unstable.
  On December 4, 2026, I added [jobs that fail at random](#jobs-that-fail-at-random) to answer that question.
- **Second reruns** are compared with first reruns using [95% intervals](#how-certain-the-rates-are). Only VS Code and Next.js have many of them, so the other workflows have wide intervals.
  On December 24, 2026, I also counted the third rerun, after two that both failed, to [compare it with another study](#comparison-with-other-studies). It is counted for all projects together, because most projects have too few of them.

## Jobs that fail at random

I wrote this definition on December 4, 2026, before collecting the jobs of failed first attempts.

A job failed at random if it ended with `failure` and passed in a later attempt of the same run. A rerun uses the same commit, so the code did not change. I match jobs by name and count each job once per run. I show the number of cases next to the number of runs in which the job failed and ran again.

I look only at failed runs that were rerun. I leave out jobs with a median under one minute in reruns, because they mostly collect the results of other jobs.

The definition can be wrong in both directions:

- **Missed:** random failures that nobody reran, that failed again in every rerun, or that GitHub reports as `cancelled`.
- **Counted by mistake:** failures with a cause outside the code that was fixed before the rerun, such as an outage, a broken dependency, or a missing label on the pull request.

## Why jobs fail at random

I wrote these rules on December 16, 2026. Before that, I had read a first sample of 743 logs, most of them from the last four weeks, to learn how each project writes its failures. That sample already showed that many random failures are not caused by tests, so I do not call these rules blind. I fixed them before reading the other logs.

GitHub keeps logs for 90 days. I first saved the logs of the jobs that failed at random up to December 6, 2026, as far back as GitHub still had them. Since then, the [weekly refresh](../data-refresh.md) reads the logs of each new week, so the causes cover only the time from the middle of September. A case is one job in one run, and its cause comes from the log of its first failed attempt. Cases without a log are counted as such. All the PyTorch logs were already gone.

[`failure_causes.py`](../../rerun_study/failure_causes.py) gives each case the first cause that fits:

| Cause | When |
| --- | --- |
| Lost machine | The log says that the machine was taken away, shut down, or never started. |
| Test | The log names at least one test that failed. |
| Download or other server | The end of the log, just before the first error, shows that a package or an image did not arrive, or that another server failed or refused the request. |
| Time limit | The end of the log shows that a step ran out of time, and no test is named. |
| Unknown | None of these. If the system killed the job with exit code 137 and nothing else fits, it counts as a lost machine. |

A test that fails because a server does not answer counts as a test, because the test depends on that server.

**Machines that leave no log.** On December 29, 2026, I looked up why some random failures have no log. If a machine loses its connection to GitHub, the job may end with only a note on its page on GitHub. The rules read logs and not these notes, so the case counts as one without a log and not as a lost machine. In the four weeks to December 20, 2026, this was the reason in 23 of the 24 cases without a log in the nine projects that are still updated: 14 in CPython, four each in Airflow and VS Code, and one in Trino. I did not change the rules, so the reports show fewer lost machines than there were.

**Which tests count.** CPython and Next.js run failed tests again in the same job, so only the tests that failed in the end count. Next.js names them by file. If more than 10 tests fail in one log, one problem broke them together. The case still counts as a test failure, but I do not count its tests one by one.

**When I name a test.** The reports list a test if it failed in at least 5 runs of at least 3 pull requests in the last four weeks. Without the second condition, a test that is broken in one pull request could look random. I added the four weeks on December 16, 2026, after the first count, because two of the tests that had failed most often had not failed since the beginning of November. The reports also show the day of the last failure, and a [recommendation](#recommendations) names a test only if it also failed in the last week of the data.

On the same day, after I had seen the list of tests, I changed how two kinds of containerd tests are named. `TestCRISuite` only starts the Kubernetes tests and fails with any of them, so I count the tests inside it instead. I also remove the labels at the end of their names, such as `[NodeConformance]`. No cause and no recommendation changed.

### How I check the rules

I read 11 random logs of each project that are not in the first sample, decide the cause myself, and only then compare it with the rules. If fewer than 90% agree, I correct the rules and check them on another new sample.

The first check, on December 16, 2026, read 88 logs, and 74 agreed (84%). In 12 of the other 14 cases the rules said "unknown" where I could see the cause, and in two they took a failed preparation step for a test. I corrected the rules with these logs before drawing the second sample. In the second check, on the same day, 82 of 88 new logs agreed (93%), so I kept the rules as they were. Five of the six differences were again "unknown" where I could see the cause. I checked only the cause this way, not every test name. Angular had no logs outside the first sample, so its rules are not checked on new logs.

On December 23, 2026, I checked the rules again, because the recommendations now depend on the names of the tests. I decided each cause and each name before I looked at the answer of the rules.

- **Names of tests:** 10 random logs of each project in which the rules named a test. All 90 names or lists of names were right.
- **Unknown causes:** 20 random logs of VS Code and Next.js that the rules called unknown. In 12 of them, I could see the cause, mostly a failed download. So I corrected the rules, read 40 other unknown logs, corrected the rules again, and read 40 more. The rules agreed with me in 26 and then in 29 of them. These are the logs that the old rules could not read, so they are harder than most.
- **All logs:** 90 random logs that I had not read before, whatever their cause. The rules agreed with me in 86 (96%), and the old rules would have agreed in 84.

Two of the four differences in the last sample had one reason. In `Compile & Hygiene` of VS Code, the system had killed a program with exit code 137, mostly ESLint, but the rules said "download". One test of this job looks for a missing file on purpose and passes, and its message, "Could not resolve", looked like a failed download. I corrected this after the sample, so I did not check the correction on new random logs. Instead, I looked at every case that it changed: 110, all in this job, and all with the exit code.

Then I read every saved log again, and saved 117 logs of the week from December 7 for this. 278 of the 6,198 cases keep their first cause, because I had not saved their logs. The main cause of each project in the last four weeks and all the recommendations stayed the same. The [study](https://danr-ghub.github.io/ci-reliability-analytics/study.html#wrong-causes) shows the causes before and after.

### What the causes change in the recommendations

Projects with no job to fix get the advice that fits the cause of most of their random failures in the last four weeks. The cause needs at least 25 cases and at least half of the cases that have a log. If the cause is a test, I recommend the test from the list above that failed in the most runs, if it also failed in the last week of the data. If there is none, I recommend a test that failed in at least 5 runs of all the logs, in at least 3 pull requests of the last four weeks, and at least once in the last week. Without such a cause or test, or without logs, the project gets a [job to start with](#recommendations).

## Predicting whether a rerun helps

I wrote this section on December 4, 2026, before training any model. I had already seen the recovery rates of the projects and their jobs over the whole period, including the part used for testing here.

The question is whether the data known when a run fails can tell if a rerun will turn it green. I use the failed runs that were rerun, because the others have no outcome.

**Data the model sees.** Only what was known when the run failed:

- which jobs failed
- how many jobs failed
- how long the longest failed job ran

Who started the rerun is left out, because nobody knows it yet at that moment.

**Training and testing.** Each project gets its own logistic regression, with the default settings of scikit-learn. It learns from the first 70% of the project's runs and is tested on the last 30%. I leave out training runs whose last rerun ended after the first test run was created, because their outcome was not known yet.

**Simple rule to beat.** Every failed run gets the recovery rate of its project in the training period.

**Comparison.** The main measure is the Brier score, the average squared difference between the predicted chance and the outcome. Lower is better. I resample the test runs 2,000 times within each project to get a 95% interval for the difference. The model is better only if the whole interval is on its side.

I also report:

- how often the model gives a higher chance to a run that turned green than to one that did not (AUC), for projects with at least 10 test runs of each kind
- what would happen if a team skipped every rerun with a predicted chance below 50%

I report the result even if the model is not better than the simple rule.

## Do automatic reruns pay off?

I wrote this section on December 4, 2026, before calculating the results. I had already seen the waiting times, the recovery rates, and the cost of reruns.

The idea is to rerun the failed jobs once, as soon as a run fails. I compare that with what people did.

**Waiting saved.** If a person started the first rerun and it succeeded, an automatic rerun would have removed the wait before it. I count no saving when the first rerun failed, or when a bot started it. The wait includes nights and weekends, so it is not working time.

**Extra job time.** Failures that people reran cost nothing extra, because that rerun only starts earlier. The extra cost comes from the failures that nobody reran. I estimate it in two steps:

1. I read the failed jobs of a fixed random sample of 150 of those failures in each project.
2. I multiply their job time by the ratio between the first reruns and the failed jobs in the runs that people reran. This adds the jobs that start after a failed job passes.

The cost uses the same ratio and the GitHub list prices from above. Work on a project's own machines has no price.

**Assumption.** Nobody knows how often the failures that nobody reran would have passed. People probably rerun the failures that look random, so the others should recover less often. I show the result for three cases: none of them pass, they pass half as often as the first reruns that people started, and they pass just as often.

**Result.** For each project I report the runs that would turn green sooner per week, the typical wait removed, the extra job hours and cost per week, and the cost for each run that turns green sooner or only because of the automatic rerun. I give no answer for projects where bots already start at least half of the first reruns.

**Changes after the first calculation.** I saw the first results before making these changes:

- Many sampled failures had no jobs, because the run never started. They are [no longer counted as failed runs](rerun-study-results.md#a-quarter-of-the-failed-runs-never-started), and I drew the sample again without them.
- The ratio now uses only reruns that kept jobs from the previous attempt. People sometimes rerun the whole workflow, and an automatic rerun would not.
- I compared the extra job time with two simpler estimates: the average partial rerun, and the failed jobs alone. For Airflow they differ almost four times from the ratio, so I give no cost for it.

## How certain the rates are

A 95% Wilson interval treats every run as independent. That is not quite true: a broken server or a bad change makes many runs fail in the same week, so they say less than independent runs. Until December 23, 2026, the reports did not allow for that. Now an interval is wider if the weeks of the project differ more than chance explains. The rates did not change.

The model [`rerun_rate_intervals`](../../dbt/models/marts/rerun/rerun_rate_intervals.sql) calculates the intervals in three steps:

1. It measures how far each week is from the average of the project, and how uncertain the share would be if each week, and not each run, were an independent result.
2. It divides this variance by the one for independent runs. The result says how many times fewer independent runs would be as certain, and it is never under 1.
3. It gives the Wilson interval for that many fewer runs.

In PyTorch, for example, 429 failed runs were rerun, but they are only as certain as about 67 independent ones. The numbers cover the data up to December 13, 2026:

| Project | Recovery | If runs were independent | Interval in the reports | Weeks | Times fewer runs |
| --- | ---: | ---: | ---: | ---: | ---: |
| PyTorch | 34.0% | 29.7–38.6% | 23.8–46.0% | 16 | 6.4 |
| CPython | 83.7% | 81.3–85.9% | 79.2–87.4% | 28 | 3.3 |
| Next.js | 77.4% | 75.8–79.0% | 74.7–79.9% | 28 | 2.7 |
| Netty | 65.0% | 59.5–70.2% | 56.6–72.6% | 43 | 2.3 |
| Airflow | 65.0% | 61.8–68.0% | 60.9–68.9% | 28 | 1.7 |
| containerd | 89.5% | 86.8–91.6% | 86.0–92.2% | 28 | 1.7 |
| Trino | 86.6% | 83.8–88.9% | 83.0–89.5% | 28 | 1.6 |
| Angular | 58.3% | 51.3–64.9% | 49.7–66.4% | 42 | 1.5 |
| Moby | 87.1% | 84.1–89.6% | 83.6–89.9% | 28 | 1.3 |
| VS Code | 82.4% | 80.9–83.7% | 80.9–83.7% | 28 | 1.0 |

Each share has its own factor: the recovery, the first reruns, the second reruns, and the reruns of bots. A month has only four or five weeks, too few to show how much they differ, so the intervals of the months use the factor of the project over all its weeks. So do the reports when you filter the dates.

The recommendations use the wider intervals too, and none of them changed. Trino was the closest: 48.2–74.1% for the second rerun and 77.7–85.0% for the first. In PyTorch, the reruns that bots start still succeed less than half of the time (19.1–39.4%), and less often after a failed build (9.4–24.1%) than after a failed test (59.9–78.3%).

The factor is an estimate too, from 16 to 43 weeks for each project. On the [invented results](#test-on-invented-results) below, the wider interval held the true share in 93% to 96% of the cases, depending on how much the runs of a week had in common. The old one held it in 95% when they had nothing in common, but only in 58.5% when they were strongly alike.

## Many comparisons

A study that compares many things finds some differences by chance alone. Until December 23, 2026, I called two shares different if their 95% intervals did not overlap, or followed the [rules of #78](#window-and-eligibility), and I did not adjust either for the number of comparisons. On that day, I adjusted all 227 comparisons of the study. I published [the method](https://github.com/DanR-ghub/ci-reliability-analytics/issues/102#issuecomment-8004095530) before I calculated any adjusted result. I already knew the results without the adjustment, so this was not a blind plan. It only means that I could not pick the adjustment with the nicest answer.

**Families.** Each question has its own family of comparisons and is adjusted on its own. The comparisons use the runs created before December 14, 2026. Both sides need at least 25 runs, and December is left out of the months, because it was not complete.

| Family | Question | Comparisons | Differences before | Confirmed now |
| --- | --- | ---: | ---: | ---: |
| `rerun-rate-months` | Did the rerun rate change from one month to the next? | 56 | 16 | 1 |
| `recovery-months` | Did the recovery change from one month to the next? | 40 | 6 | 0 |
| `recovery-new-weeks` | Is the recovery different in the new weeks than in the original window (#78)? | 10 | 0 | 0 |
| `rerun-rate-summer` | Is the rerun rate different in the summer than in the original window (#78)? | 9 | 0 | 0 |
| `recovery-summer` | Is the recovery different in the summer than in the original window (#78)? | 9 | 1 | 0 |
| `rerun-rate-projects` | Which projects have a different rerun rate? | 45 | 40 | 29 |
| `recovery-projects` | Which projects have a different recovery? | 45 | 36 | 29 |
| `second-rerun` | Does a second rerun succeed less often than the first? | 9 | 4 | 3 |
| `bot-reruns` | Do the results behind the advice about bots hold? | 4 | 3 | 2 |

PyTorch is not in `second-rerun`, because bots start most of its reruns, and not in the two summer families, because its original window covers most of the summer.

**Adjustment.** I use the method of Holm at 5% in each family. It limits the chance of even one false difference in a family, and the comparisons do not have to be independent. They are not: May is compared with both April and June, and every project with nine others. The false discovery rate would confirm more differences, but it accepts that some of them are false. There are nine families, so one false difference somewhere in the study is still possible.

**Weeks.** The standard error of a difference comes from how much the weeks differ, and it is never smaller than for independent runs.

- **Two months of a project:** I pool the spread of the weeks around their own month over the whole project. The degrees of freedom are the weeks minus the months.
- **The other comparisons:** I use how much each week moves the difference. The degrees of freedom are the effective number of weeks minus one, from the group that has fewer of them. That number is the square of all runs divided by the sum of the squared runs of each week, so one large week cannot count as several. Every comparison has at least five.

All p-values are two-sided and come from Student's t.

**Result.** Before the adjustment, 106 of the 227 comparisons showed a difference. 64 of them are confirmed, and no new one appeared. Of the 22 changes between two months, one is: the rerun rate of Angular fell from 16% in February to 4% in March. The seed [`rate_comparisons.csv`](../../dbt/seeds/rate_comparisons.csv) has every comparison with its family, and the [study](https://danr-ghub.github.io/ci-reliability-analytics/study.html#comparisons) explains the results.

**What happens with a difference that is not confirmed.** It stays in the study and in the notes, marked as possibly chance. The results of [#78](https://github.com/DanR-ghub/ci-reliability-analytics/issues/78) stay as they were registered, with the adjusted value next to them. The recommendations still follow [their own rules](#recommendations), which compare the intervals above, because they must also work every week on new data. If a recommendation rests on a difference that is not confirmed, its project page says so. That is the case only for the second rerun in Trino.

**Checks.** I calculated everything a second time with separate code, and all 227 comparisons agreed. The weekly refresh does not repeat the adjustment, because testing again every week until something is confirmed would bring the false differences back.

### Test on invented results

Before I used the method, I tested it with [`check_comparisons.py`](../../rerun_study/check_comparisons.py). It keeps the real number of runs in each week and draws the results at random, 4,000 times, so I know what is true in them. I repeated it for four cases, from runs of a week that have nothing in common to runs that are strongly alike. The table shows the lowest and the highest value of the four cases.

| Family | At least one false difference, if nothing is different | Real differences of 20 percentage points that it finds |
| --- | ---: | ---: |
| `rerun-rate-months` | 0.6–6.7% | 3–96% |
| `recovery-months` | 0.4–6.7% | 4–46% |
| `recovery-new-weeks` | 0.0–0.6% | 9–73% |
| `rerun-rate-summer` | 0.1–0.8% | 14–100% |
| `recovery-summer` | 0.0–0.9% | 9–73% |
| `rerun-rate-projects` | 0.3–3.4% | 88–100% |
| `recovery-projects` | 0.4–3.0% | 66–100% |
| `second-rerun` | 2.3–4.9% | 34–61% |
| `bot-reruns` | 0.2–2.4% | 26–68% |

False differences are about as rare as they should be. The price is that the method misses many real ones, above all between two months. When the weeks differ clearly, it finds only 3% to 18% of the real changes of 20 points there. So "not confirmed" does not mean "no change".

## Recommendations

I wrote these rules on December 4, 2026, after seeing all the results. They only sum up what the data already shows. Every project goes through the same rules, and each rule needs at least 25 cases, except for a test to fix and the job to start with. [Differences between the projects](#differences-between-the-projects) lists what is not the same in their data.

On December 8, 2026, I checked every recommendation against the newest weeks and changed the rules for jobs to fix and for bots. On the same day, I added the rule for the tests that fail at random ([why](rerun-study-results.md#new-recommendation-rules)). These rules are also written after seeing the results.

On December 22, 2026, I replaced the advice to find the tests that fail at random, because it named nothing to fix. Its place took the job to start with, the wider rule for naming a test, and the rule that tells builds from tests in the reruns of bots ([why](rerun-study-results.md#concrete-advice-for-every-project)). I wrote these rules after I had seen what they give for Moby and PyTorch.

On December 23, 2026, I added the condition that a recommended test also failed in the last two weeks of the data, because the advice for Trino named a test that the project had already fixed ([why](rerun-study-results.md#a-test-that-had-stopped-failing)). For the same reason, the failures of tests that have stopped no longer count when I choose the job to start with. I chose the two weeks after I had seen the data.

Later that day, I shortened the two weeks to one and used the same check for the jobs to fix, because the advice for VS Code named a job whose failures came mostly from tests that had stopped ([why](rerun-study-results.md#a-job-that-failed-because-of-stopped-tests)). A test has stopped if it is in the list of tests above but did not fail at random in the last week of the data. A failure comes from stopped tests if its log names only such tests. I also added that 25 random failures in the last four weeks are enough for a job to fix. Without that, the first job of Next.js would have dropped out, although it still failed at random 73 times. I chose the week and the 25 after I had seen what they give.

On December 25, 2026, I added a list of tests that their project has fixed, [`confirmed_fixes.csv`](../../dbt/seeds/confirmed_fixes.csv), because the next weekly refresh would have named a test that Trino had fixed the day after its last failure ([why](rerun-study-results.md#a-test-that-was-fixed-after-its-last-failure)). A test on the list also counts as stopped, even if it failed in the last week, until it fails at random in a run created after the fix. I add a test by hand, after reading the change that fixed it.

On the same day, the 95% intervals in these rules became [wider](#how-certain-the-rates-are) for projects whose weeks differ a lot, and I corrected the [causes of the failures](#how-i-check-the-rules). Neither changed a recommendation.

| Recommendation | When I give it |
| --- | --- |
| Fix this job first | The job has at least 25 random failures and at least 10% of all of them in the project, and it still fails at random: its last four weeks have at least 25 random failures, or at least half those of an average four weeks if that is fewer. Failures that come from stopped tests do not count in the last four weeks. The shards of a job, such as `test prod (3/10)`, count as one job. Every job that qualifies gets a recommendation, the one with the most random failures first. With three or more, they share one recommendation. |
| Fix this test first, move long jobs off Spot machines, or make downloads more reliable | No job qualifies for the rule above, the project's jobs failed at random at least 25 times in the last four weeks, and the logs show a [main cause](#why-jobs-fail-at-random). If the cause is a test, one test must also have failed often enough, and at least once in the last week, and it must not be on the list of fixed tests. |
| Check the failure before a second rerun | The second rerun succeeds less often than the first, and their 95% intervals do not overlap. |
| Rerun the failed jobs once, automatically | People typically wait at least an hour, and removing the wait costs at most $2 per run, even if none of the failures nobody reran would pass. |
| Limit the reruns that bots start | Most reruns that bots start fail again: with at least 25 of them, the 95% interval of their success is below 50%. |
| Let bots rerun tests, but not builds | The rule above holds, and the first bot reruns after a failed build succeed less often than those after a failed test. Each group needs at least 25 reruns, and their 95% intervals must not overlap. A run in which both a build and a test failed counts in neither group. The names of the jobs tell a build from a test. This advice replaces the one above. |
| Start with this job | The random failures are spread over many jobs, as above, but the logs show no main cause, no test can be recommended, or no log is left. It names the job with the most random failures in the last four weeks of the data, without the failures that come from stopped tests. The reason under it counts all of the job's failures. A project that no other rule fits gets it too, even with fewer than 25 cases, so every project has something to start with. Jobs with a median time under a minute are left out, and the shards of a job count as one job. |

A project's recommendations come in this order: jobs to fix or the main cause, the automatic rerun, the second rerun, bots, and the job to start with. Costs in the recommendations are GitHub list prices from December 3, 2026, over all weeks of the data.

A rule gives no advice where the numbers are too small or too close to call.

The rules for stopped tests and for jobs to fix have limits:

- **A quiet test is not always a fixed one.** On the six Mondays from October 12 to November 16, 2026, I listed the tests as the rule does and looked at the next four weeks. Of the tests that had been quiet for one to two weeks, 30 of 81 failed at random again (37%), compared with 104 of 169 of those that had failed in the last week (62%) and 11 of 97 of those that had been quiet for longer (11%). The same test can count on several Mondays ([query](../../dbt/analyses/quiet_tests_that_fail_again.sql)). So the advice can leave out a test that will come back. It can name the test again once it fails. A week with few runs, such as the one of a holiday, also makes a test look quiet.
- **The list of fixed tests is not complete.** I look for a fix only when the advice names a test or a job, so other tests may be fixed without being on the list. The list has no jobs, because a job usually runs many tests, and one fix rarely covers all of them. A pull request that does not contain the fix yet can also bring a test back too early.
- **A job that started to fail lately can be missed.** A job to fix needs at least 10% of all the random failures of its project. In the four weeks to December 13, 2026, `Linux / Remote (integration)` in VS Code failed at random 88 times and `Linux / Electron (extension host)` 63 times, but they have only 3% and 2% of all of them, so the rule leaves them out.
- **The main cause still counts stopped tests.** It describes what kind of problem a project has, and not which test to fix.

## Differences between the projects

Every project goes through the same SQL, the same thresholds, and the same formulas in both reports. No rule for the recommendations names a project. What differs is the data. The numbers in this table cover the data up to December 13, 2026.

| Difference | Projects | What it changes |
| --- | --- | --- |
| Start of the data | Angular and Netty start on February 9, 2026, the others on June 1. | Angular and Netty have few reruns and need more weeks. An average four weeks in the rule for jobs to fix covers all the weeks of a project. |
| Sample | PyTorch is a random sample of 16,186 of its 51,636 runs, and it ends on September 20, 2026. | Its counts are about a third of the real ones. Its rates should be close to the real ones, but they are less certain. Its last four weeks are older than those of the others, and it has no costs, because they cover November. |
| Logs | GitHub had deleted all the logs of PyTorch before I started to save them. The others have logs from the middle of September. | PyTorch has no causes and no tests, so only the rules that need no logs can give it advice. |
| Check of the causes | Angular had no logs outside the first sample. | Its causes follow the same rules, but I did not check them on new logs. |
| Names of tests | Each test tool writes its failures in its own way, so I read each one with its own pattern. Next.js names the file of a test, and Angular often the target. In CPython and Next.js, which run failed tests again in the same job, only the tests that failed in the end count. | A name in Next.js or Angular can stand for several tests. |
| Jobs that stop CI on purpose | Only PyTorch has such jobs. | Their runs do not count as failed ([why](rerun-study-results.md#pytorch-runs-that-asked-for-no-ci)). |
| Bots | They start 86% of the reruns in PyTorch, 21% in Airflow, and fewer than 3% elsewhere. | I estimate automatic reruns only where people start most of the reruns, so PyTorch has no estimate. |
| Machines | PyTorch runs almost all reruns on its own machines, and VS Code and Airflow a part of them. | The costs leave out the hours without a price, and the reports show them separately. |
| Cost of automatic reruns | In Airflow, three ways to estimate it differ almost four times. | Its page shows no such cost. |
| Advice for lost machines | Its text names Spot machines, because those are what Airflow loses. | If machines were the main cause in another project, I would have to check this text first. |
| Notes by hand | The page of VS Code has a note on how its jobs changed, and the notes on the [trend](trends-over-time.md) cover the changes I could explain. | They explain numbers and change none. |

## Comparison with other studies

I found these studies only when my own results were already published, and compared the results on December 24, 2026. So the question, the sample, and the measures of this study do not come from them. The [study](https://danr-ghub.github.io/ci-reliability-analytics/study.html#other-studies) shows the comparison. I read every number in the paper itself, and [`fixed.json`](../../scripts/study/fixed.json) names the table or section it comes from.

**Which studies.** I looked for studies that measured how often a rerun of a failed CI run succeeds, or what causes failures that go away without a change in the code.

| Study | Data | What differs from this study |
| --- | --- | --- |
| [Huang and Lin, 2026](https://jiangnanpro.github.io/assets/pdf/3795771.pdf) (doi 10.1145/3795771) | Reruns in GitHub Actions in 3,320 Java projects in 2023 | They count every run with more than one attempt, on all branches and for all events. The causes come from the 100 cases with the most failed reruns, not from a random sample. |
| [Ge and Zhang, 2026](https://arxiv.org/abs/2602.02307), preprint | GitHub Actions in 1,960 Java projects, September 2023 to August 2024 | A failure is flaky if the same job passed in another attempt of the same run. The causes come from patterns in the logs. I use only the share of tests. |
| [Maipradit et al., 2023](https://arxiv.org/abs/2308.10078) | Code reviews of OpenStack, August 2012 to June 2022 | They count versions of a change whose CI failed and was started again, and compare the first result with the last. |
| [Durieux et al., 2020](https://arxiv.org/abs/2003.11772) | Builds on Travis CI, late 2019 | They report 46.77%, once of the restarted builds and once of those that had failed. |
| [Aïdasso et al., 2025](https://arxiv.org/abs/2501.04976) | Jobs of 80 projects at TELUS, a company, February 2018 to July 2024 | A category comes from patterns in the logs. One of 46 is a flaky test. |

I did not compare the share of failures that are rerun or the time until a rerun, because these studies define them too differently.

**The data of Huang and Lin, counted again.** Of their 17,034 cases, 12,537 (74%) ended in a success. Their count covers runs whose first attempt did not fail: 5,693 only waited for approval, and for 2,949 the file has no attempts. The authors [published the data](https://github.com/jiangnanpro/Reruns-of-GHA-workflow), so I kept only the runs whose first attempt failed, and counted each once. [`recount_huang_lin.py`](../../rerun_study/recount_huang_lin.py) does this. A run counts as green if any later attempt succeeded.

| Runs | Projects | Failed first and rerun | Turned green | Share |
| --- | ---: | ---: | ---: | ---: |
| All | 1,139 | 7,577 | 5,616 | 74% |
| Pull requests only | 338 | 931 | 489 | 53% |

| Rerun, after reruns that all failed | Reruns | Succeeded | Share | Share with the projects of the third reruns |
| --- | ---: | ---: | ---: | ---: |
| First | 7,577 | 4,437 | 59% | 46% |
| Second | 1,563 | 688 | 44% | 33% |
| Third | 620 | 201 | 32% | 32% |

The last column shows what the first and second reruns would have if they came from the same projects, in the same proportions, as the third ones. The fall is smaller there, so a part of it comes from projects where reruns help less often in general.

I used `data/dataframes/dataframe_job_rerun_distinct_with_conclusion.csv.gz` at commit `080aa9edd5f54c4e9dc5675ea75bc0f545c37ff3`, with the SHA-256 `d91f6179d8cabdbbc94130b96eacdcaf49155a8f159d42a3bd751708238939d4`. The file is not in this repository, because it is not mine.

**Limits.** Their file does not say whether a job started. In this study, a run that never started a job does not count as failed, so in their data such runs can be among the failed ones. I did not test whether the differences between the studies could be chance. The studies cover other projects, years, and CI services, so I cannot say which of these explains a difference.
