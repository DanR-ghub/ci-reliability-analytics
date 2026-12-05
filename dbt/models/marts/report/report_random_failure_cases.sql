-- Each failed job that ran again in the same run, and whether it passed. Jobs under a minute are left out.
select repository, run_id, job_name as job, passed
from {{ ref('rerun_random_failure_cases') }}
where median_seconds >= 60
