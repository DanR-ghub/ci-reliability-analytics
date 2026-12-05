{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Pairs every failure of a job with its later results in the same run.
with reruns as (
    select j.repository, j.run_id, j.run_attempt, j.name, j.conclusion
    from {{ source('rerun_input', 'jobs') }} as j
    join {{ source('rerun_input', 'attempts') }} as a using (repository, workflow_id, run_id, run_attempt)
    join {{ ref('rerun_run_outcomes') }} as r using (repository, workflow_id, run_id)
    join {{ source('rerun_input', 'cohorts') }} as c
        on c.repository = r.repository and c.workflow_id = r.workflow_id
        and r.created_at >= c.window_start and r.created_at < c.window_end
    where r.rerun_initial_failure
        and a.run_attempt > 1 and a.run_started_at < c.attempt_start_cutoff
        and j.started_at >= greatest(a.run_started_at, r.created_at)
        and j.conclusion <> 'skipped'
),

failures as (
    select repository, run_id, 1 as run_attempt, name from {{ source('rerun_input', 'failed_jobs') }}
    union all
    select repository, run_id, run_attempt, name from reruns where conclusion = 'failure'
),

expected as (
    select f.repository, f.name as job_name,
        count(distinct f.run_id) as failures_run_again,
        count(distinct f.run_id) filter (where l.conclusion = 'success') as random_failures
    from failures as f
    join reruns as l
        on l.repository = f.repository and l.run_id = f.run_id and l.name = f.name and l.run_attempt > f.run_attempt
    group by all
)

select repository, job_name
from expected as e
full outer join {{ ref('rerun_random_failures') }} as m using (repository, job_name)
where e.failures_run_again is distinct from m.failures_run_again
    or e.random_failures is distinct from m.random_failures
