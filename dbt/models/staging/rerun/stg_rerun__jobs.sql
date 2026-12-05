-- One row per job of an attempt after the first.
select
    repository,
    workflow_id,
    run_id,
    run_attempt,
    job_id,
    name,
    labels,
    status,
    conclusion,
    started_at,
    completed_at
from {{ source('rerun_input', 'jobs') }}
