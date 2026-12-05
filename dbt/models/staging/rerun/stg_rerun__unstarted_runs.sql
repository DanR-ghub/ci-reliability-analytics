-- Failed runs in which no job started.
select
    repository,
    run_id
from {{ source('rerun_input', 'unstarted_runs') }}
