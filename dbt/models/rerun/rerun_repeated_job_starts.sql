-- One row for each job that started again in a partial rerun.
select o.repository, o.workflow_id, o.run_id, o.run_attempt, o.job_id, j.name as job_name, o.job_execution_seconds
from {{ ref('rerun_partial_reruns') }} as p
join {{ ref('rerun_job_outcomes') }} as o using (repository, workflow_id, run_id, run_attempt)
join {{ source('rerun_input', 'jobs') }} as j using (repository, workflow_id, run_id, run_attempt, job_id)
where o.start_attribution = 'started_in_attempt' and o.conclusion <> 'skipped'
