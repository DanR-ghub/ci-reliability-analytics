-- How often each job starts again in reruns that kept other jobs from the previous attempt.
with partial_reruns as (
    select repository, workflow_id, run_id, run_attempt
    from {{ ref('rerun_job_outcomes') }}
    where initially_failed
    group by all
    having bool_or(start_attribution = 'carried_forward')
),

totals as (
    select repository, workflow_id, count(*) as partial_reruns
    from partial_reruns
    group by all
)

select
    o.repository,
    o.workflow_id,
    j.name as job_name,
    count(distinct (o.run_id, o.run_attempt)) as repeated_in,
    any_value(t.partial_reruns) as partial_reruns,
    repeated_in / any_value(t.partial_reruns) as share,
    median(o.job_execution_seconds) as median_seconds
from partial_reruns
join {{ ref('rerun_job_outcomes') }} as o using (repository, workflow_id, run_id, run_attempt)
join {{ source('rerun_input', 'jobs') }} as j using (repository, workflow_id, run_id, run_attempt, job_id)
join totals as t using (repository, workflow_id)
where o.start_attribution = 'started_in_attempt' and o.conclusion <> 'skipped'
group by all
