-- When a rerun of a failed run turned green.
select
    repository,
    run_id,
    green_attempt,
    failed_at,
    green_at
from {{ source('rerun_input', 'recovery_times') }}
