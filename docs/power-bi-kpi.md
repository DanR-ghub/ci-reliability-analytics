# Power BI pilot recovery KPI

[Open the Power BI project](../powerbi/PilotRecovery.pbip). Its PBIR report and TMDL semantic model are versioned as text. In Power BI Desktop, refresh the Import model to load the fixture snapshot. The snapshot is embedded in the project and works without a gateway, source credentials, or a local database.

Use the Sample, Repository, and UTC Date slicers on the Pilot recovery page. The KPI cards show the counts and the recovery fraction for the selected runs. The table breaks the measures down by fixture group, repository, workflow ID, and UTC run creation date. A stacked bar shows the counts of initially failed runs with and without a later success. The header date is the latest UTC date in the embedded sample. Select **Portfolio** to view Microsoft TypeScript, Google Guava, and Docker Compose. **Control** includes the observed pytest example and the synthetic cases.

A run counts toward the denominator when attempt 1 concluded with failure. It counts toward the numerator once when a later attempt succeeded. The measure divides the recovered count by the initially failed count within the current filter context. A zero denominator returns blank. The observed examples were selected to exercise the calculation. A repository-level estimate requires a cohort of all qualifying runs in a defined window. Synthetic controls have no repository or workflow identifier. The report labels the missing repository as **Synthetic control** and displays an em dash for the workflow ID. The underlying fields retain their missing values.

## Refresh the embedded snapshot

Run these commands from the repository root using the Python environment in the [local pipeline guide](local-pipeline.md).

```console
python scripts/run_pilot.py
python scripts/export_powerbi_pilot.py data/local/pilot.duckdb
```

Reopen the PBIP project and refresh the model after exporting. The exporter includes the repository and workflow identifiers needed for filtering, converts run creation timestamps into UTC calendar dates, and reads only the verified run-level SQL results.

## Compare SQL and DAX

Run the [SQL query](../powerbi/validation/recovery-parity.sql) against `data/local/pilot.duckdb`. In Power BI Desktop, run the [DAX query](../powerbi/validation/recovery-parity.dax) in DAX query view after refresh. Compare the counts exactly and the unrounded rates within `1e-9`. Compare SQL `NULL` with DAX `BLANK()`. Use the report slicers to confirm that the table and its totals respond to repository and UTC date selections.

The five slices below were verified on 2026-11-30. The SQL query ran against the local DuckDB pilot database, and the DAX query ran against the open `PilotRecovery.pbip` model. Both returned the counts shown. The unrounded rates matched exactly, including SQL `NULL` and DAX `BLANK()` when the denominator was zero. Re-exporting from DuckDB reproduced the eight embedded run rows.

| Slice | Runs | Initially failed | Recovered | SQL rate | DAX rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| All fixtures | 8 | 6 | 5 | 0.8333333333333334 | 0.8333333333333334 |
| Portfolio | 3 | 3 | 3 | 1 | 1 |
| TypeScript workflow 73 | 1 | 1 | 1 | 1 | 1 |
| 2026-11-26 UTC | 5 | 3 | 2 | 0.6666666666666666 | 0.6666666666666666 |
| Zero initial failures | 1 | 0 | 0 | `NULL` | `BLANK()` |

## Verify report slicers in Power BI Desktop

The **Pilot recovery** table rendered with the following rows and totals. The report displays the recovery rate as a percentage rounded to one decimal place.

| Slicer selection | Table rows shown | Runs | Initially failed | Recovered | Displayed rate |
| --- | --- | ---: | ---: | ---: | ---: |
| All fixtures | All fixture groups | 8 | 6 | 5 | 83.3% |
| Sample = Portfolio | Microsoft TypeScript, Google Guava, and Docker Compose | 3 | 3 | 3 | 100.0% |
| Sample = Portfolio and Repository = `microsoft/TypeScript` | TypeScript workflow 73 | 1 | 1 | 1 | 100.0% |
| UTC Date from 2026-11-26 through 2026-11-26 | All groups on 2026-11-26 UTC | 5 | 3 | 2 | 66.7% |
| Sample = Portfolio and UTC Date = 2026-11-26 | Docker Compose | 1 | 1 | 1 | 100.0% |

Clearing the slicers restored the overall total of 8 runs, 6 initially failed runs, and 5 recoveries (83.3%).
