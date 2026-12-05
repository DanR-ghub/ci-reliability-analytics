-- Failed jobs of a sample of failed runs that nobody reran.
select
    repository,
    run_id,
    job_id,
    name,
    seconds
from {{ source('rerun_input', 'failed_jobs') }}
