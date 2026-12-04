-- Jobs that failed and later passed in the same run, which means on the same commit.
with reruns as (
    select o.repository, o.workflow_id, o.run_id, o.run_attempt, j.name, o.conclusion, o.job_execution_seconds
    from {{ ref('rerun_job_outcomes') }} as o
    join {{ source('rerun_input', 'jobs') }} as j using (repository, workflow_id, run_id, run_attempt, job_id)
    where o.initially_failed and o.start_attribution = 'started_in_attempt' and o.conclusion <> 'skipped'
),

failures as (
    select repository, run_id, name, 1 as run_attempt
    from {{ source('rerun_input', 'failed_jobs') }}
    union all
    select repository, run_id, name, run_attempt
    from reruns
    where conclusion = 'failure'
),

first_failures as (
    select repository, run_id, name, min(run_attempt) as failed_attempt
    from failures
    group by all
),

cases as (
    select r.repository, r.workflow_id, r.run_id, r.name, bool_or(r.conclusion = 'success') as passed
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

select
    c.repository,
    c.workflow_id,
    c.name as job_name,
    count(*) as failures_run_again,
    count(*) filter (where c.passed) as random_failures,
    any_value(d.median_seconds) as median_seconds
from cases as c
join durations as d using (repository, workflow_id, name)
group by all
