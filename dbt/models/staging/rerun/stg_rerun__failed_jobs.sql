-- Jobs that failed in the first attempt of every failed run that was rerun, and of a random sample of the others.
select
    repository,
    run_id,
    job_id,
    name,
    seconds
from {{ source('rerun_input', 'failed_jobs') }}
