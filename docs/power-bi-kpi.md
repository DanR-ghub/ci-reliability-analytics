# Power BI pilot recovery KPI

Open [PilotRecovery.pbip](../powerbi/PilotRecovery.pbip) with its adjacent Report and SemanticModel folders in Power BI Desktop. Refresh the Import model on first open. The project loads the embedded pilot snapshot.

## Pilot methodology

The snapshot contains manually selected runs. It is a non-random sample with no fixed observation window, and its rates describe only the selected observations. Repository population estimates require all qualifying runs within a defined observation window.

Initially failed runs with a later success, divided by all initially failed runs. Low n means fewer than 5 initially failed runs.

The first attempt must conclude with failure. Each qualifying Run ID contributes once to the denominator and contributes once to the numerator if a later attempt of that Run ID succeeds. Dashboard measures exclude synthetic fixtures. Show validation fixtures to inspect them in the separate validation table. A zero denominator appears as an em dash. The difference also requires a denominator in each group.

Confidence intervals are Wilson score intervals at 95%. The independent difference uses the Newcombe hybrid score method without continuity correction. A difference interval containing zero is labelled Inconclusive. These intervals communicate small denominators within the pilot and do not account for the non-random selection of runs. Weekly values use summed recovered and initially failed counts for each Monday-based UTC week, clipped to the active window. The chart plots the last in-window date of each weekly bucket.

The snapshot has a latest observed date and no recorded refresh timestamp. The pilot input omits reliable attempt timestamps and excluded status totals.

## Desktop interactions

- Use Group and Repositories to filter the page. The Repositories slicer supports native multi-selection and Search from its visual menu.
- The UTC date picker opens on November 20–26, 2026 UTC, the final seven days of this snapshot. Pick a manual range or use Relative with Last date as the anchor and 7, 30, or 90 days. The calendar ends on the latest date in the snapshot. Clearing the date selection shows the full calendar.
- The trend offers Daily and Weekly views and optional Wilson endpoint markers. The page-level Group slicer filters the trend and the rest of the report. Portfolio uses circles and Control uses smaller diamonds. Native markers have fixed sizes by series and can overlap when groups share a date and rate. The trend draws individual observations to leave gaps visible. The missing-date and zero-denominator summaries are separate strips below the percentage plot. Wide windows show the earliest missing dates and a remaining count.
- Use the repository matrix hierarchy controls to expand or collapse run IDs. Select a repository to filter the dedicated Run details table, which contains the GitHub Run URL. The Repositories slicer provides search. The matrix uses native scrolling and fixed report columns.
- Use the Run details or repository visual menu to export its filtered CSV in Desktop. Save the current filter state as a report bookmark. A recipient-specific link to a filtered view is available from the published Power BI service; this local PBIP has no service URL or share-link action.
- Tooltip documentation for the recovery definition is available on the information button with the Methodology link.

## Validation and expected results

Run [pilot-observed.sql](../powerbi/validation/pilot-observed.sql) against the local DuckDB pilot snapshot. Evaluate [pilot-observed.dax](../powerbi/validation/pilot-observed.dax) in the report's DAX query view with the default pilot settings and compare the outputs.

| Cohort | Runs | Failed first | Recovered | Rate / difference | 95% interval |
| --- | ---: | ---: | ---: | ---: | --- |
| Portfolio | 3 | 3 | 3 | 100.0% | 43.9–100% |
| Control | 1 | 1 | 1 | 100.0% | 20.7–100% |
| Overall | 4 | 4 | 4 | 100.0% | 51.0–100% |
| Portfolio − Control | — | — | — | 0.0 pp | −56.1 to +79.3 pp |

The full validation snapshot has 8 runs, 6 first-attempt failures, and 5 recoveries. [The original SQL comparison](../powerbi/validation/recovery-parity.sql) and [DAX query](../powerbi/validation/recovery-parity.dax) cover the fixture baseline, workflow slice, and zero-denominator case.

Before release, check the Group, Repositories, UTC date picker (manual and Last date relative ranges), display options, repository expand/collapse, GitHub run link, and filtered CSV in Power BI Desktop. Confirm the 7d window is November 20–26, 2026 UTC, that the missing dates are November 20, 21, 22, and 25, and that toggling validation leaves the observed KPIs unchanged.

## Refresh the embedded snapshot

```console
python scripts/run_pilot.py
python scripts/export_powerbi_pilot.py data/local/pilot.duckdb
```

Refresh the Import model after updating its source expression. The [local pipeline guide](local-pipeline.md) describes the environment and verification.
