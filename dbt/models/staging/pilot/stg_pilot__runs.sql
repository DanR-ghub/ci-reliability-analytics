-- One row per run of the pilot.
select
    fixture,
    source_kind,
    repository,
    workflow_id,
    run_id,
    head_sha,
    created_at,
    latest_attempt
from {{ source('pilot', 'runs') }}
