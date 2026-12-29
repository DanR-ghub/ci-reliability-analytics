# Weekly data refresh

Every Monday, a GitHub Actions workflow collects the weeks of pull request runs that have finished, rebuilds the reports, and opens a pull request. Nothing changes on `main` until I review and merge it.

```text
Monday 05:23 UTC   .github/workflows/data-refresh.yml starts on a GitHub runner
        │  scripts/refresh_data.py
        ▼
GitHub API  ──►  one new folder per project and week in data/raw
        │  helper files, manifest, dbt build and tests, data/gold, project pages, site
        ▼
branch data-refresh  ──►  pull request to main  ──►  I review and merge
                                                          │
                     the browser report is published, the Power BI template loads the new CSV files
```

## Which weeks it collects

A week runs from Monday to Sunday in UTC. The workflow collects a week once it ended at least 7 days ago. A rerun counts only if it starts before the cutoff of its window, one week after the window ends, as in the [earlier studies](analysis/rerun-cohort-v0.2.md). So by the time a week is collected, every rerun that counts has happened, and the week never changes again.

The cutoff now comes one week after each week, not one week after a window of 8 or 41 weeks. A run in a new week has 7 to 14 days for its reruns, while a run early in the first windows had up to 9 weeks. In the first windows, half of the first reruns of failed runs started within 50 minutes after the run was created, 95% within a day, and 99.5% within 7 days. So the shorter time should change the rates very little, but the new weeks count reruns a little more strictly.

Each project continues where its newest folder in `data/raw` ends. The first study windows end on November 23, 2026, so the first new week, November 23 to 29, arrives on December 7. If the workflow misses a Monday, the next run collects every week it missed.

Each week gets its own folder, for example `data/raw/microsoft-vscode/2026-11-23--2026-11-30/`. Earlier folders never change. The windows of a project must follow each other without a gap or an overlap, and a dbt test fails if they do not.

Costs always cover the last complete month of the data, the same calendar month for every project, so that the projects can be compared. A project whose data ends earlier, such as PyTorch, has no costs: the reports show them as empty, not as zero. A week belongs to the month of its Thursday, as in the trend over time, and the month moves on with the first refresh that collects its last week. Everything else covers the whole period of each project.

### Why not download the last month and append the new rows

I considered downloading the last month every week and appending only the rows newer than the newest date in the data. I chose whole weeks instead:

- A run that failed last week can still be rerun this week. Appending only new rows would miss those reruns, or a new row would change a run that is already saved.
- A finished week never changes, so each folder is saved once, and its digest in the manifest stays valid.
- Every week reads only the runs of one week, not of a month, so it uses fewer API requests.

## What it does

[`scripts/refresh_data.py`](../scripts/refresh_data.py) runs the steps in this order, because each step needs the one before it:

1. [`capture_data.py`](../rerun_study/capture_data.py) saves the runs, attempts, and rerun jobs of each finished week.
2. The database is built from all folders, while the new ones still lack their helper files.
3. [`capture_unstarted_runs.py`](../rerun_study/capture_unstarted_runs.py) finds failed runs in which no job started. They do not count as failures. A run that GitHub has deleted in the meantime still counts, because nobody can tell any more whether a job started.
4. The database is built again with that correction.
5. [`capture_recovery_times.py`](../rerun_study/capture_recovery_times.py) and [`capture_failed_jobs.py`](../rerun_study/capture_failed_jobs.py) read the runs that turned green and the jobs that failed. The random sample of 150 unrepeated failures is drawn in each week, so a new week never changes the sample of an earlier one. A run that GitHub has deleted in the meantime gets no time to green.
6. The database is built again, because the failed jobs show which jobs failed at random.
7. [`capture_failure_causes.py`](../rerun_study/capture_failure_causes.py) reads the logs of those jobs before GitHub deletes them.
8. The database is built once more, from complete folders only.
9. The report tables in `data/gold`, the project pages, the browser report, the full study, and the numbers at the top of the README are written again, and the tests run.

The database loads only files recorded in `data/manifest.csv`, so [`write_manifest.py`](../scripts/write_manifest.py) runs after each step that adds files.

Any error stops the run, and the workflow opens no pull request, so a failed collection changes nothing. The next Monday tries the same weeks again. A few runs or logs that GitHub has deleted are not an error, but the collection stops if most runs of a project are missing.

The workflow commits as DanR-ghub to the branch `data-refresh` and opens a pull request to `main`. If last week's pull request is still open, the new run rebuilds the branch from `main` with all weeks that `main` does not have yet, and updates the same pull request. So there is never more than one.

## The token

The workflow needs a token for two things: to read the GitHub API with a higher rate limit, and to push the branch and open the pull request.

Every workflow run gets its own `GITHUB_TOKEN`, but GitHub does not start other workflows for a pull request opened with it, so the checks would not run. The pull request would also come from `github-actions[bot]`. So the workflow uses a fine-grained personal access token of my account, stored as the repository secret `DATA_REFRESH_TOKEN`. It acts as me, but only in this repository, and only with these permissions:

| Permission | Access | Why |
| --- | --- | --- |
| Contents | Read and write | Push the branch `data-refresh` |
| Pull requests | Read and write | Open and update the pull request |
| Metadata | Read | Required by GitHub for every token |

A fine-grained token can also read public repositories, which is all the collection needs from the other projects.

### Create the token

1. On GitHub, open **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
2. Name it `ci-reliability data refresh` and set the expiration to one year. Put the expiry date in a calendar.
3. Under **Repository access**, choose **Only select repositories** and pick `ci-reliability-analytics`.
4. Under **Permissions**, set **Contents** and **Pull requests** to **Read and write**.
5. Generate the token and copy it. GitHub shows it only once.
6. In the repository, open **Settings → Secrets and variables → Actions → New repository secret**. Name it `DATA_REFRESH_TOKEN` and paste the token.

The workflow stops with an error if the secret is missing. When the token expires, the workflow fails with HTTP 401. Create a new token the same way and replace the secret.

## Review the pull request

The description of the pull request lists the new weeks and, for each project, the last day of the data and how the runs, failed runs, and rates changed. Before I merge it:

1. The checks must pass. They rebuild everything from the raw files in the pull request and fail if any file differs.
2. The new folders in `data/raw` must be the weeks the description lists, one per project, and `data/manifest.csv` must add one row per new file.
3. The changes in the rates should be small. One week adds about 4% to the runs of a project that started on June 1. A large jump means I should read the runs of that week before I merge. If the project's CI changed, I add a note to [`trend_notes.csv`](../dbt/seeds/trend_notes.csv), as [Results over time](analysis/trends-over-time.md#notes-on-larger-changes) describes.
4. The advice must not name a test that is already fixed. For each test that it names, I look in the history of its project for a fix after the last failure. If I find one, I add the test to [`confirmed_fixes.csv`](../dbt/seeds/confirmed_fixes.csv), build the [results](analysis/rerun-study-results.md#rebuild-the-results) and the [website](browser-report.md#rebuild-the-site) again, and commit the change to the branch `data-refresh`. I merge it before the next run, because that run writes the branch again. The list holds no jobs, so the advice names a job until it fails less often. If the project has merged a fix for the job, I say so on the project's page. I also read why the job failed last: if its machine lost the connection to GitHub, there may be no log, and only a note on GitHub gives the reason.

After the merge, the [Browser report workflow](../.github/workflows/pages.yml) publishes the site, and the Power BI report shows the new data at its next refresh, because it reads the CSV files from `main`. The template [`RerunStudy.pbit`](../powerbi/RerunStudy.pbit) holds no data and loads the files each time someone opens it, so it needs no refresh. [`RerunStudy.pbix`](../powerbi/RerunStudy.pbix) keeps its own copy of the data, which I refresh by hand with each release.

## Run it by hand

In the repository, open **Actions → Weekly data refresh → Run workflow**, or run:

```console
gh workflow run data-refresh.yml
```

To run it on my computer, with a token in `GITHUB_TOKEN`:

```console
python scripts/refresh_data.py
python scripts/refresh_data.py --now 2026-12-14T00:00:00Z
```

`--now` collects the weeks finished by that time instead of now. Use it only for a test on a copy of the repository: a week collected before its cutoff misses reruns.

## What it does not update

- **PyTorch.** GitHub lists none of its pull request runs for whole weeks, for example 0 runs from October 5 to 11, 2026. The collection stops at an empty week, so PyTorch stays the sample of June 1 to September 20, 2026.
- **The adjustment for many comparisons.** I calculated the [227 comparisons](analysis/rerun-study-protocol.md#many-comparisons) once, for the runs up to December 13, 2026, and keep them in [`rate_comparisons.csv`](../dbt/seeds/rate_comparisons.csv). The 95% intervals and the recommendations that use them do change every week.
- **The record of the original study.** The [study protocol](analysis/rerun-study-protocol.md) and the [study results](analysis/rerun-study-results.md#do-reruns-help) after the recommendation table describe the data up to November 22, 2026, on purpose. The notes on the trend over time stay as they are until I add new ones.

## Size

One week adds about 0.7 MB of raw files and a similar amount to the CSV files in `data/gold`, so about 75 MB a year. [Data architecture](data-architecture.md#why-the-raw-files-are-in-git) explains when I would move the files out of git.
