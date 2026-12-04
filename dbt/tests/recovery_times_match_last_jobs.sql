{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- GitHub does not publish when an attempt ended, so I use the time of its last update.
-- It must usually be within five seconds of the end of the last job. Single runs may differ more.
with last_jobs as (
    select repository, run_id, run_attempt as green_attempt, max(completed_at) as last_job_end
    from {{ source('rerun_input', 'jobs') }}
    group by all
)

select median(abs(date_diff('second', last_job_end, green_at))) as typical_difference
from {{ source('rerun_input', 'recovery_times') }}
join last_jobs using (repository, run_id, green_attempt)
having typical_difference > 5
