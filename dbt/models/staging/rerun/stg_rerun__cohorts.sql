-- One row per workflow in the study, with its time window.
select
    repository,
    workflow_id,
    window_start,
    window_end,
    attempt_start_cutoff,
    listed_runs
from {{ source('rerun_input', 'cohorts') }}
