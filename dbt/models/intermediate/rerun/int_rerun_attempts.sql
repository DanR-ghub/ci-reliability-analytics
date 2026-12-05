-- Every attempt with the start of the attempt before it and the cutoff of the window of its run.
-- Attempts that started at or after the cutoff are kept, so that runs can be checked for them.
select
    a.repository,
    a.workflow_id,
    a.run_id,
    a.run_attempt,
    a.run_started_at,
    a.status,
    a.conclusion,
    a.has_job_listing,
    a.by_bot,
    lag(a.run_started_at) over (partition by a.repository, a.workflow_id, a.run_id order by a.run_attempt)
        as previous_attempt_start,
    w.attempt_start_cutoff,
    a.run_started_at < w.attempt_start_cutoff as started_before_cutoff
from {{ ref('stg_rerun__attempts') }} as a
join {{ ref('int_rerun_run_windows') }} as w using (repository, workflow_id, run_id)
