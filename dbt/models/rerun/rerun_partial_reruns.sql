-- Reruns of failed runs that kept other jobs from the previous attempt.
select repository, workflow_id, run_id, run_attempt
from {{ ref('rerun_job_outcomes') }}
where initially_failed
group by all
having bool_or(start_attribution = 'carried_forward')
