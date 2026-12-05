-- Reruns of eligible runs that started before the cutoff of their workflow.
select
    r.repository,
    r.workflow_id,
    r.run_id,
    r.created_at as run_created_at,
    r.initially_failed,
    a.run_attempt,
    a.run_started_at as attempt_started_at,
    a.has_job_listing,
    a.by_bot,
    a.conclusion
from {{ ref('int_rerun_runs') }} as r
join {{ ref('int_rerun_attempts') }} as a using (repository, workflow_id, run_id)
where r.eligibility = 'eligible'
    and a.run_attempt > 1
    and a.started_before_cutoff
