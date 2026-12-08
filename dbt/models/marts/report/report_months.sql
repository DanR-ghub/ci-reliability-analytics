-- One row per project and month, for the trend over time. A week runs from Monday to Sunday and belongs to the
-- month of its Thursday, which holds most of its days, so no week is split between two months. Like report_projects, it has only the projects in the
-- seed projects.
with weeks as (
    select
        p.repository,
        p.window_end,
        monday::date as monday,
        date_trunc('month', monday + interval 3 day)::date as month
    from {{ ref('int_rerun_periods') }} as p,
        generate_series(p.window_start, p.window_end - interval 1 day, interval 7 day) as t(monday)
    where p.repository in (select repository from {{ ref('projects') }})
),

months as (
    select
        repository,
        month,
        count(*) as weeks,
        -- The Thursdays of the whole calendar month, whether the data covers them or not.
        (
            select count(*)
            from generate_series(month, month + interval 1 month - interval 1 day, interval 1 day) as d(day)
            where isodow(day) = 4
        ) as weeks_in_month,
        -- The data ends with the month if the Thursday of the next week falls in the next month.
        max(monday) + 10 >= (month + interval 1 month)::date as ends_with_month,
        any_value(window_end) as window_end
    from weeks
    group by repository, month
),

runs as (
    select
        repository,
        date_trunc('month', date_trunc('week', created_at) + interval 3 day)::date as month,
        count(*) as runs
    from {{ ref('rerun_run_outcomes') }}
    group by all
),

failed as (
    select
        repository,
        date_trunc('month', date_trunc('week', created_at) + interval 3 day)::date as month,
        count(*) as failed_runs,
        count(*) filter (where rerun) as rerun_runs,
        count(*) filter (where recovered) as recovered_runs,
        sum(usd) as usd,
        round(sum(own_seconds) / 3600.0, 2) as own_hours
    from {{ ref('report_failed_runs') }}
    group by all
)

select
    m.repository,
    m.month,
    m.weeks,
    m.weeks_in_month,
    case
        when m.weeks = m.weeks_in_month then 'Complete'
        -- The newest data of the report ends inside this month, so later weeks will add to it.
        when not m.ends_with_month and m.window_end = max(m.window_end) over () then 'In progress'
        else 'Partial'
    end as status,
    coalesce(r.runs, 0) as runs,
    coalesce(f.failed_runs, 0) as failed_runs,
    coalesce(f.rerun_runs, 0) as rerun_runs,
    coalesce(f.recovered_runs, 0) as recovered_runs,
    coalesce(f.usd, 0) as usd,
    coalesce(f.own_hours, 0) as own_hours
from months as m
left join runs as r using (repository, month)
left join failed as f using (repository, month)
