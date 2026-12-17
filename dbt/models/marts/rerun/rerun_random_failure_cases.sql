-- One row for each job that failed in a run and ran again later in the same run, which means on the same commit.
-- passed is true if the job passed in a later attempt. failed_job_id is its first failure, whose log shows the cause.
with reruns as (
    select o.repository, o.workflow_id, o.run_id, o.run_attempt, o.job_id, j.name, o.conclusion, o.job_execution_seconds
    from {{ ref('rerun_job_outcomes') }} as o
    join {{ ref('stg_rerun__jobs') }} as j using (repository, workflow_id, run_id, run_attempt, job_id)
    where o.initially_failed and o.start_attribution = 'started_in_attempt' and o.conclusion <> 'skipped'
),

failures as (
    select repository, run_id, job_id, name, 1 as run_attempt
    from {{ ref('stg_rerun__failed_jobs') }}
    union all
    select repository, run_id, job_id, name, run_attempt
    from reruns
    where conclusion = 'failure'
),

first_failures as (
    select
        repository, run_id, name, min(run_attempt) as failed_attempt, arg_min(job_id, (run_attempt, job_id)) as failed_job_id
    from failures
    group by all
),

cases as (
    select
        r.repository, r.workflow_id, r.run_id, r.name, f.failed_job_id, bool_or(r.conclusion = 'success') as passed
    from first_failures as f
    join reruns as r using (repository, run_id, name)
    where r.run_attempt > f.failed_attempt
    group by all
),

durations as (
    select repository, workflow_id, name, median(job_execution_seconds) as median_seconds
    from reruns
    group by all
)

select c.repository, c.workflow_id, c.run_id, c.name as job_name, c.failed_job_id, c.passed, d.median_seconds
from cases as c
join durations as d using (repository, workflow_id, name)
