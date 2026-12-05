-- One row per attempt of a run.
select
    repository,
    workflow_id,
    run_id,
    run_attempt,
    run_started_at,
    status,
    conclusion,
    has_job_listing,
    by_bot
from {{ source('rerun_input', 'attempts') }}
