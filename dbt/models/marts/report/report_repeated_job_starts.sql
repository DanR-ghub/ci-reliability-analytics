-- Each job that started again in a partial rerun, once per rerun. Jobs under a minute are left out.
select distinct s.repository, s.run_id, s.run_attempt, s.job_name as job
from {{ ref('rerun_repeated_job_starts') }} as s
join {{ ref('rerun_repeated_jobs') }} as j using (repository, workflow_id, job_name)
where j.median_seconds >= 60
