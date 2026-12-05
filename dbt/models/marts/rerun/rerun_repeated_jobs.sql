-- How often each job starts again in reruns that kept other jobs from the previous attempt.
with totals as (
    select repository, workflow_id, count(*) as partial_reruns
    from {{ ref('rerun_partial_reruns') }}
    group by all
)

select
    s.repository,
    s.workflow_id,
    s.job_name,
    count(distinct (s.run_id, s.run_attempt)) as repeated_in,
    any_value(t.partial_reruns) as partial_reruns,
    repeated_in / any_value(t.partial_reruns) as share,
    median(s.job_execution_seconds) as median_seconds
from {{ ref('rerun_repeated_job_starts') }} as s
join totals as t using (repository, workflow_id)
group by all
