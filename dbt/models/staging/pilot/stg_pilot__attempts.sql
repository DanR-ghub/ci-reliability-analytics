-- One row per attempt of a pilot run.
select
    fixture,
    run_id,
    run_attempt,
    status,
    conclusion,
    run_started_at
from {{ source('pilot', 'attempts') }}
