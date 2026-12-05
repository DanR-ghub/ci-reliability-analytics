-- One row per workflow run, as GitHub listed it.
select
    repository,
    workflow_id,
    run_id,
    created_at,
    status,
    conclusion,
    latest_attempt
from {{ source('rerun_input', 'runs') }}
