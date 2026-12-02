{{ config(materialized='ephemeral') }}

select
    r.repository,
    r.workflow_id,
    r.run_id,
    r.created_at as run_created_at,
    r.initially_failed,
    a.run_attempt,
    a.run_started_at as attempt_started_at,
    a.has_job_listing
from {{ ref('rerun_run_outcomes') }} as r
join {{ source('rerun_input', 'cohorts') }} as c using (repository, workflow_id)
join {{ source('rerun_input', 'attempts') }} as a using (repository, workflow_id, run_id)
where r.eligibility = 'eligible'
    and a.run_attempt > 1
    and a.run_started_at < c.attempt_start_cutoff
