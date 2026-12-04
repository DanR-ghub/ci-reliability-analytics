{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- GitHub does not publish when an attempt ended, so I use the time of its last update.
-- In at most 2% of runs may it differ from the end of the last job by more than a minute.
with last_jobs as (
    select repository, run_id, run_attempt as green_attempt, max(completed_at) as last_job_end
    from {{ source('rerun_input', 'jobs') }}
    group by all
)

select count(*) as runs, count(*) filter (where abs(date_diff('second', last_job_end, green_at)) > 60) as differing
from {{ source('rerun_input', 'recovery_times') }}
join last_jobs using (repository, run_id, green_attempt)
having differing > 0.02 * runs
