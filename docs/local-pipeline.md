warning: in the working copy of 'docs/local-pipeline.md', LF will be replaced by CRLF the next time Git touches it
# Local pilot pipeline

Run the pilot with Python 3.12 from the repository root in an activated virtual environment. The setup downloads dependencies. The subsequent build uses local fixtures and runs without GitHub credentials or Fabric.

```console
python -m pip install -r requirements.txt
python scripts/run_pilot.py
```

The command loads the fixtures into a temporary DuckDB database, runs `dbt build`, and compares the SQL results with `data/pilot/expected.json`. It writes `data/local/pilot.duckdb` after successful validation. A failed rebuild leaves the previous output available. The pull request workflow runs the same command.

Use `--fixtures PATH` to select a different fixture directory and `--output PATH` to select a different `.duckdb` file.

## Data model

| Relation | Grain | Purpose |
| --- | --- | --- |
| `raw.runs` | Fixture and run ID | Source context, revision, creation time, and latest attempt number. |
| `raw.attempts` | Fixture, run ID, and attempt number | Terminal outcome and attempt start. |
| `raw.jobs` | Fixture, run ID, attempt number, and job ID | Observed listing rows and source timestamps, including carried-forward rows. |
| `analytics.run_recovery` | Fixture and run ID | Run creation timestamp, first attempt conclusion, and flags for initial failure and recovery. |
| `analytics.recovery_rate` | Fixture | Validated counts and rate for each sample. |

The loader retains published timestamps as UTC instants, including anomalous job rows. The recovery metric uses attempt outcomes. A later time metric must exclude invalid durations and identify carried-forward job rows before attributing compute time.

## Recovery after initial failure

The denominator is the number of runs whose first attempt concluded with `failure`. The numerator counts those runs once if any later attempt concluded with `success`. A first-attempt failure with no later success stays in the denominator. Runs that initially succeeded, required approval, or were cancelled remain outside it. A zero denominator produces SQL `NULL` and appears as `N/A` in the command output.

dbt checks that every run has attempts numbered from 1 through its recorded latest attempt. It also verifies that attempts and jobs have parents and that the recovery rate stays within its expected bounds. The command fails on any mismatch against fixture expectations, including a mismatch in the number of runs.

| Fixture | Runs | Initially failed | Recovered | Recovery rate |
| --- | ---: | ---: | ---: | ---: |
| TypeScript | 1 | 1 | 1 | 100% |
| Guava | 1 | 1 | 1 | 100% |
| Docker Compose | 1 | 1 | 1 | 100% |
| pytest control | 1 | 1 | 1 | 100% |
| Synthetic | 4 | 2 | 1 | 50% |

Each observed sample contains a selected failure-to-success example. The rates verify the calculation on these cases. Workflow-level recovery estimates require a broader cohort that includes all qualifying first-attempt failures.

For the first Power BI model, use the run-level flags to compute the sum of recovered runs divided by the sum of initially failed runs within the current filter context. Compare both counts and the resulting measure with SQL, including a selection with a zero denominator. The fixture summary provides a compact reference for that comparison.
