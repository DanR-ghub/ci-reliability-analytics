-- One row per failed run. Costs count only in the cost month: the last complete month of the data, the same
-- calendar month for every project. A project whose data ends earlier has no costs.
with cost_month as (
    select max(last_complete_month) as month
    from {{ ref('int_rerun_periods') }}
    where repository in (select repository from {{ ref('projects') }})
),

reruns as (
    select
        repository,
        workflow_id,
        run_id,
        count(*) as reruns,
        any_value(first_rerun_by_bot) as first_rerun_by_bot,
        any_value(conclusion = 'success') filter (where rerun_number = 1 and previous_conclusion = 'failure')
            as first_rerun_succeeded,
        any_value(conclusion = 'success') filter (where rerun_number = 2 and previous_conclusion = 'failure')
            as second_rerun_succeeded
    from {{ ref('reruns_after_failure') }}
    group by all
),

costs as (
    select
        repository,
        workflow_id,
        run_id,
        sum(usd) as usd,
        coalesce(sum(job_execution_seconds) filter (where usd is not null), 0) as priced_seconds,
        coalesce(sum(job_execution_seconds) filter (where usd is null), 0) as own_seconds
    from {{ ref('rerun_job_costs') }}
    group by all
)

select
    r.repository,
    r.run_id,
    r.created_at,
    date_trunc('month', date_trunc('week', r.created_at) + interval 3 day)::date = (select month from cost_month)
        as in_cost_period,
    r.rerun_initial_failure as rerun,
    r.recovered,
    case e.first_rerun_by_bot when true then 'Bot' when false then 'Person' end as started_by,
    t.seconds_to_green,
    e.first_rerun_succeeded,
    e.second_rerun_succeeded,
    coalesce(e.reruns, 0) as reruns,
    coalesce(k.usd, 0) as usd,
    coalesce(k.priced_seconds, 0) as priced_seconds,
    coalesce(k.own_seconds, 0) as own_seconds
from {{ ref('rerun_run_outcomes') }} as r
join {{ ref('int_rerun_periods') }} as c using (repository, workflow_id)
left join reruns as e using (repository, workflow_id, run_id)
left join costs as k using (repository, workflow_id, run_id)
left join {{ ref('rerun_recovery_times') }} as t using (repository, workflow_id, run_id)
where r.initially_failed
