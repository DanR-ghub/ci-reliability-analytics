{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Counts the first three reruns again, from the results of all attempts of each failed run in one text, such as
-- "failure success". A run counts for its third rerun only if the first two failed.
with histories as (
    select a.repository, string_agg(a.conclusion, ' ' order by a.run_attempt) || ' ' as results
    from {{ source('rerun_input', 'attempts') }} as a
    join {{ ref('rerun_run_outcomes') }} as r using (repository, workflow_id, run_id)
    join {{ source('rerun_input', 'cohorts') }} as c
        on c.repository = r.repository and c.workflow_id = r.workflow_id
        and r.created_at >= c.window_start and r.created_at < c.window_end
    where r.rerun_initial_failure and a.run_attempt > 1 and a.run_started_at < c.attempt_start_cutoff
    group by a.repository, a.run_id
),

expected as (
    select
        repository,
        n as rerun_number,
        count(*) as reruns,
        count(*) filter (where starts_with(results, repeat('failure ', n - 1) || 'success ')) as successful_reruns
    from histories, unnest([1, 2, 3]) as numbers(n)
    where starts_with(results, repeat('failure ', n - 1)) and len(string_split(results, ' ')) > n
    group by all
),

counted as (
    select repository, rerun_number, sum(reruns) as reruns, sum(successful_reruns) as successful_reruns
    from {{ ref('rerun_success_by_number') }}
    group by all
)

select repository, rerun_number, e.reruns as expected_reruns, c.reruns, e.successful_reruns as expected_successes, c.successful_reruns
from expected as e
full join counted as c using (repository, rerun_number)
where e.reruns is distinct from c.reruns or e.successful_reruns is distinct from c.successful_reruns
