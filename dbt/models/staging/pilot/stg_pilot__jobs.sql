-- One row per job of a pilot attempt.
select
    fixture,
    run_id,
    run_attempt,
    job_id,
    status,
    conclusion,
    started_at,
    completed_at
from {{ source('pilot', 'jobs') }}
