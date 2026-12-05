{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

with expected_jobs as (
    select j.repository, j.workflow_id, j.run_id, j.run_attempt, j.job_id,
        date_diff('second', j.started_at, j.completed_at) as seconds
    from {{ source('rerun_input', 'jobs') }} as j
    join {{ source('rerun_input', 'attempts') }} as a using (repository, workflow_id, run_id, run_attempt)
    join {{ ref('rerun_run_outcomes') }} as r using (repository, workflow_id, run_id)
    join {{ source('rerun_input', 'cohorts') }} as c
        on c.repository = r.repository and c.workflow_id = r.workflow_id
        and r.created_at >= c.window_start and r.created_at < c.window_end
    where r.eligibility = 'eligible'
        and a.run_attempt > 1 and a.run_started_at < c.attempt_start_cutoff
        and j.started_at >= greatest(a.run_started_at, r.created_at)
        and j.completed_at > j.started_at
        and j.status = 'completed' and j.conclusion in ('success', 'failure', 'cancelled', 'timed_out')
),

modeled as (
    select repository, workflow_id, run_id, run_attempt, job_id, job_execution_seconds as seconds
    from {{ ref('rerun_job_outcomes') }}
    where job_execution_seconds is not null
),

expected_totals as (
    select c.repository, c.workflow_id, count(e.job_id) as jobs, sum(e.seconds) as seconds,
        count(e.job_id) filter (where r.initially_failed) as jobs_after_failure,
        sum(e.seconds) filter (where r.initially_failed) as seconds_after_failure
    from (select distinct repository, workflow_id from {{ source('rerun_input', 'cohorts') }}) as c
    left join expected_jobs as e using (repository, workflow_id)
    left join {{ ref('rerun_run_outcomes') }} as r using (repository, workflow_id, run_id)
    group by c.repository, c.workflow_id
)

select repository, workflow_id, 'job' as grain
from expected_jobs as e
full outer join modeled as m using (repository, workflow_id, run_id, run_attempt, job_id)
where e.seconds is distinct from m.seconds

union all

select repository, workflow_id, 'workflow' as grain
from expected_totals as e
full outer join {{ ref('rerun_workflow_job_time') }} as m using (repository, workflow_id)
where e.jobs is distinct from m.eligible_job_rows
    or e.seconds is distinct from m.job_execution_seconds
    or e.jobs_after_failure is distinct from m.eligible_job_rows_after_initial_failure
    or e.seconds_after_failure is distinct from m.job_execution_seconds_after_initial_failure
