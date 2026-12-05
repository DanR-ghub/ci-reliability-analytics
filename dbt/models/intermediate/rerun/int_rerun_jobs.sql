-- Jobs of qualifying reruns. A job that started before its attempt was carried over from an earlier attempt.
select
    a.repository,
    a.workflow_id,
    a.run_id,
    a.run_attempt,
    a.initially_failed,
    a.attempt_started_at,
    j.job_id,
    j.status,
    j.conclusion,
    j.started_at,
    j.completed_at,
    case
        when j.started_at is null or j.started_at < a.run_created_at then 'unknown'
        when j.started_at < a.attempt_started_at then 'carried_forward'
        else 'started_in_attempt'
    end as start_attribution
from {{ ref('int_rerun_qualifying_attempts') }} as a
join {{ ref('stg_rerun__jobs') }} as j using (repository, workflow_id, run_id, run_attempt)
