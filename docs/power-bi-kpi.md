# Power BI report

The report shows how often failed CI runs recover after a rerun and how much job execution time reruns record. Open [PilotRecovery.pbix](../powerbi/PilotRecovery.pbix) in Power BI Desktop to view it offline. To edit it, open [PilotRecovery.pbip](../powerbi/PilotRecovery.pbip) with its adjacent Report and SemanticModel folders and refresh the Import model on first open. All data is embedded in the model.

| Page | Data | Use it to |
| --- | --- | --- |
| Pilot recovery | Four selected runs from TypeScript, Guava, Docker Compose, and pytest | Check the recovery calculation and its confidence intervals on known cases. |
| Reruns & recovery | 4,375 eligible runs from TypeScript, Guava, and Docker Compose over 56 days | Compare rerun rates, recovery rates, and job execution time by workflow. |
| Run evidence | The runs, attempts, and job rows behind the 56-day results | Trace a result to its source rows on GitHub. |

## Rerun and recovery methodology

The 56-day study covers runs created in `[2026-09-28T00:00:00Z, 2026-11-23T00:00:00Z)` and attempts that started before `2026-11-30T00:00:00Z`. Conclusions reflect what GitHub reported at retrieval. The [study report](analysis/three-workflow-rerun-cohort-56d.md) documents eligibility, coverage, and source checks.

| Measure | Definition |
| --- | --- |
| Initial failures | Eligible runs whose first attempt concluded with `failure`. |
| Rerun | Initial failures with at least one qualifying later attempt. |
| Recovered | Initial failures with a later qualifying attempt that concluded with `success`. |
| Recovered / failures | Recovered runs divided by all initial failures. |
| Recovered / reruns | Recovered runs divided by initial failures that were rerun. |
| Job seconds | Execution time of eligible jobs in rerun attempts. Parallel jobs each count in full. |
| % after failure | Share of job seconds that belongs to runs whose first attempt failed. |

Each Run ID counts once per rate. The intervals next to the rates are 95% Wilson score intervals. A zero denominator leaves the rate blank. Workflows have different trigger mixes and sample sizes, so each one is reported separately.

The job coverage table separates empty listings, where GitHub returned zero jobs, from missing listings, which were unavailable. Elapsed recovery time is unavailable because the public API yielded zero of the 96 verified attempt-end timestamps it requires.

## Pilot methodology

The pilot contains manually selected failure-to-success runs. Its 100% recovery rate follows from that selection and describes only these cases. The sample is non-random and has no fixed observation window.

The recovery rate divides initially failed runs with a later success by all initially failed runs. Each qualifying Run ID contributes once to the denominator and at most once to the numerator. The rates exclude synthetic validation fixtures. A zero denominator appears as an em dash, and the difference requires a denominator in each group.

The strips on the KPI cards show 95% Wilson score intervals. The difference between Portfolio and Control uses the Newcombe hybrid score method without continuity correction and reads Inconclusive when its interval contains zero. The intervals reflect the small number of runs and do not account for how the runs were selected. The page shows a small-sample warning when either group has fewer than 5 initially failed runs.

Weekly points sum recovered and initially failed runs for each Monday-based UTC week, clipped to the active window. The chart plots each week at its last date in the window. The snapshot has no recorded refresh time or excluded-status counts.

## Use the report

### Pilot recovery

- The date preset offers 7, 30, or 90 days ending on the latest snapshot date. A custom range overrides the preset. **Active date range (UTC)** shows the dates in use.
- **Group** and **Repository** filter the page. **Clear filters** resets the selections.
- The trend offers daily or weekly points and optional confidence intervals. Labels such as `1/1` show recovered and initially failed runs. Gray points below 0% mark periods with no observed runs.
- **Validation fixtures** lists the synthetic cases under Data availability and leaves the observed rates unchanged.

### Reruns & recovery

- **Workflow** narrows every table and chart to the selected workflows.
- **Inspect run evidence** opens the source rows.

### Run evidence

- The page opens with a worked example from Docker Compose. Set **Runs shown** to **All runs** to browse every run in the selected workflow, or find a run by its ID.
- Select a run to list its numbered attempts, then select an attempt to list its jobs. **Open run** links to the run on GitHub.
- **Time classification** shows whether a job counts toward job seconds or why it is excluded.

## Validation

Each SQL query runs against the local DuckDB build. Its DAX counterpart runs in the report's DAX query view.

| Scope | SQL | DAX |
| --- | --- | --- |
| 56-day results by workflow, a single-run trace, and empty selections | [rerun-parity.sql](../powerbi/validation/rerun-parity.sql) | [rerun-parity.dax](../powerbi/validation/rerun-parity.dax) |
| Observed pilot rates and intervals | [pilot-observed.sql](../powerbi/validation/pilot-observed.sql) | [pilot-observed.dax](../powerbi/validation/pilot-observed.dax) |
| Pilot baseline with validation fixtures | [recovery-parity.sql](../powerbi/validation/recovery-parity.sql) | [recovery-parity.dax](../powerbi/validation/recovery-parity.dax) |

Expected 56-day results:

| Workflow | Initial failures | Rerun | Recovered | Recovered / failures | 95% interval | Recovered / reruns | 95% interval |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- |
| TypeScript | 908 | 14 | 13 | 1.4% | 0.8–2.4% | 92.9% | 68.5–98.7% |
| Guava | 70 | 2 | 2 | 2.9% | 0.8–9.8% | 100.0% | 34.2–100.0% |
| Docker Compose | 165 | 41 | 33 | 20.0% | 14.6–26.8% | 80.5% | 66.0–89.8% |

Expected pilot results with the default settings:

| Group | Runs | Initially failed | Recovered | Rate / difference | 95% interval |
| --- | ---: | ---: | ---: | ---: | --- |
| Portfolio | 3 | 3 | 3 | 100.0% | 43.9–100.0% |
| Control | 1 | 1 | 1 | 100.0% | 20.7–100.0% |
| Overall | 4 | 4 | 4 | 100.0% | 51.0–100.0% |
| Portfolio − Control | — | — | — | 0.0 pp | −56.1 to +79.3 pp |

The pilot baseline including validation fixtures has 8 runs, 6 initial failures, and 5 recoveries.

## Rebuild the embedded data

Close the project in Power BI Desktop and run these commands from the repository root. The [local pipeline guide](local-pipeline.md) describes the environment.

```console
python scripts/run_pilot.py
python scripts/export_powerbi_pilot.py data/local/pilot.duckdb
python scripts/run_rerun_kpis.py data/cohorts/typescript-ci-2026-09-28--2026-11-23.json.gz data/cohorts/guava-ci-2026-09-28--2026-11-23.json.gz data/cohorts/docker-compose-ci-2026-09-28--2026-11-23.json.gz --output data/local/rerun-report.duckdb
python scripts/export_powerbi_reruns.py data/local/rerun-report.duckdb
```

Open the project, refresh the Import model, and save the PBIX again. The pull request workflow repeats the export and fails if the embedded data differs from the source snapshots.
