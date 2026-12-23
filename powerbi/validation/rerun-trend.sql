-- Every number the trend shows per project and month. Compare it with rerun-trend.dax.
-- It reads the analytics tables, not report_months, so it checks that model too.
-- A week runs from Monday to Sunday in UTC, whatever time zone DuckDB runs in, and belongs to the month of its Thursday.
with weeks as (
    select
        k.repository,
        k.window_end,
        date_trunc('month', w.monday + interval 3 day)::date as month,
        w.monday::date as monday
    from (
        select repository, timezone('UTC', window_start) as window_start, timezone('UTC', window_end) as window_end
        from analytics.rerun_workflow_kpis
    ) as k,
        generate_series(k.window_start, k.window_end - interval 1 day, interval 7 day) as w(monday)
),

months as (
    select
        repository,
        month,
        count(*) as weeks,
        -- The Thursdays of the calendar month, the weeks that a complete month has.
        (select count(*) from range(month, month + interval 1 month, interval 1 day) as d(day) where dayofweek(day) = 4)
            as weeks_in_month,
        max(monday) + 10 >= (month + interval 1 month)::date as ends_with_month,
        any_value(window_end) = max(any_value(window_end)) over () as newest
    from weeks
    group by repository, month
),

runs as (
    select
        repository,
        date_trunc('month', date_trunc('week', timezone('UTC', created_at)) + interval 3 day)::date as month,
        count(*) as workflow_runs,
        count(*) filter (where initially_failed) as failed_runs,
        count(*) filter (where initially_failed and rerun_initial_failure) as rerun_runs,
        count(*) filter (where initially_failed and recovered) as recovered_runs
    from analytics.rerun_run_outcomes
    group by all
),

costs as (
    select
        r.repository,
        date_trunc('month', date_trunc('week', timezone('UTC', r.created_at)) + interval 3 day)::date as month,
        sum(c.usd) as cost_usd,
        -- Job time on the projects' own machines, which have no price.
        sum(c.job_execution_seconds) filter (where c.usd is null) / 3600 as own_hours
    from analytics.rerun_job_costs as c
    join analytics.rerun_run_outcomes as r using (repository, workflow_id, run_id)
    where r.initially_failed
    group by all
)

select
    m.repository,
    strftime(m.month, '%Y-%m') as month,
    m.weeks,
    m.weeks_in_month,
    case
        when m.weeks = m.weeks_in_month then 'Complete'
        when not m.ends_with_month and m.newest then 'In progress'
        else 'Partial'
    end as status,
    coalesce(r.workflow_runs, 0) as workflow_runs,
    coalesce(r.failed_runs, 0) as failed_runs,
    coalesce(r.rerun_runs, 0) as rerun_runs,
    coalesce(r.recovered_runs, 0) as recovered_runs,
    round(r.rerun_runs / nullif(r.failed_runs, 0), 6) as rerun_rate,
    round(r.recovered_runs / nullif(r.rerun_runs, 0), 6) as recovery,
    round(coalesce(c.cost_usd, 0), 3)::double as cost_usd,
    round(coalesce(c.cost_usd, 0) / nullif(r.recovered_runs, 0), 3)::double as cost_per_green_run,
    round(coalesce(c.own_hours, 0), 2)::double as own_hours
from months as m
left join runs as r using (repository, month)
left join costs as c using (repository, month)
order by m.repository, m.month;
