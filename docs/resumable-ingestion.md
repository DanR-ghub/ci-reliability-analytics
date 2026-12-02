# Resumable GitHub Actions ingestion

The ingestion command collects completed workflow runs, attempts, and attempt job listings into a DuckDB store. It retains the same fields as the [pilot data model](local-pipeline.md). Request metadata and raw GitHub responses stay out of the store. Each database is scoped to one repository and numeric workflow ID.

## Run the pipeline

Use Python 3.12 and the environment from the [local pipeline guide](local-pipeline.md). The CLI accepts an optional `GITHUB_TOKEN` environment variable. For authenticated reads, use a token scoped to read Actions on the source repository. Public repositories can also be read anonymously within GitHub's rate limits.

Bootstrap a store with an inclusive start and an exclusive end. The example uses the public TypeScript workflow from the pilot.

```console
python scripts/ingest_github.py incremental --repository microsoft/TypeScript --workflow-id 73 --database data/local/typescript-ingest.duckdb --since 2026-11-24T00:00:00Z --until 2026-11-25T00:00:00Z
```

For subsequent incremental batches, omit `--since`. The collector scans from the last completed checkpoint minus seven days, bounded by the original start. Change the window with `--lookback-days` as needed. Omit `--until` to collect up to the current UTC second. A resumed batch reuses its saved window.

Use **backfill** with explicit bounds to revisit a historical interval. The incremental checkpoint stays at its last completed value. GitHub filters runs by creation time, so a rerun or revised conclusion outside the rolling lookback needs a backfill over its original creation date.

Use **rebuild** with the same source and explicit bounds in a new database to reconcile a complete historical interval. A failed rebuild can resume in its original destination. Keep the original ingestion store until the comparison is complete.

Materialize the run-level and recovery-rate models from a completed ingestion store:

```console
python scripts/run_pilot.py --ingested data/local/typescript-ingest.duckdb --output data/local/typescript-kpi.duckdb
```

The output is written after dbt's checks pass. While a batch is pending, the KPI command stops without replacing the previous output. The default `python scripts/run_pilot.py` path continues to use the offline fixtures.

## Recovery guarantees

- The database keeps stable keys for runs, attempts, and jobs listed per attempt. Each transaction writes the run's latest attempt number, its new attempts, and their job observations.
- Job rows without completed status or a recorded conclusion go to `ingestion.job_exclusions` with their original keys, status, conclusion, and timestamps. The CLI reports how many exclusions the store contains.
- An interrupted batch keeps its original range and its committed runs. Repeat the command to resume. The collector skips unchanged attempts and refreshes the latest attempt and its job rows if the run listing shows a new conclusion for that same attempt number. Use a fresh rebuild to discover revisions the run listing cannot expose, such as a changed job on an earlier attempt. The incremental checkpoint advances after the full range succeeds.
- The client follows GitHub's pagination links and checks counts and keys before accepting a result list. It splits UTC time windows at the 1,000-run cap and reports an error if a one-second window still reaches it. Retries respect the server's rate-limit headers and stop after a bounded number of attempts. When a requested wait exceeds the retry budget, resume later.
- The collector loads completed runs. If a listing fails or an attempt record cannot be loaded, the batch reports the error and retains its checkpoint for retry.

The relevant GitHub API contracts are documented in [Workflow runs](https://docs.github.com/en/rest/actions/workflow-runs), [Workflow jobs](https://docs.github.com/en/rest/actions/workflow-jobs), and [REST API rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api).

## Reconciliation test

```console
python -m unittest discover -s tests -p test_resumable_ingestion.py -v
```

The offline simulation interrupts the second jobs page of a run, resumes the pending batch, and then adds a successful rerun outside the rolling lookback. An explicit backfill collects that attempt. A full rebuild from the same simulated inputs produces identical raw rows and dbt outputs.

| Result | Resumed and backfilled | Full rebuild |
| --- | ---: | ---: |
| Run keys | 4 | 4 |
| Attempt keys | 5 | 5 |
| Job listing keys | 10 | 10 |
| Initially failed runs | 2 | 2 |
| Recovered runs | 1 | 1 |
| Recovery rate | 50.0% | 50.0% |
