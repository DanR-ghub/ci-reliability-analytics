-- The months of a project cover each of its weeks once, so they add up to the whole project.
with months as (
    select
        repository,
        sum(weeks) as weeks,
        sum(runs) as runs,
        sum(failed_runs) as failed_runs,
        sum(rerun_runs) as rerun_runs,
        sum(recovered_runs) as recovered_runs,
        sum(usd) as usd
    from {{ ref('report_months') }}
    group by repository
),

projects as (
    select
        p.repository,
        (datediff('day', p.first_day, p.last_day) + 1) // 7 as weeks,
        p.listed_runs as runs,
        count(f.run_id) as failed_runs,
        count(f.run_id) filter (where f.rerun) as rerun_runs,
        count(f.run_id) filter (where f.recovered) as recovered_runs,
        coalesce(sum(f.usd), 0) as usd
    from {{ ref('report_projects') }} as p
    left join {{ ref('report_failed_runs') }} as f using (repository)
    group by p.repository, p.first_day, p.last_day, p.listed_runs
)

select p.repository
from projects as p
full join months as m using (repository)
where m.repository is null
    or p.repository is null
    or (m.weeks, m.runs, m.failed_runs, m.rerun_runs, m.recovered_runs) is distinct from
        (p.weeks, p.runs, p.failed_runs, p.rerun_runs, p.recovered_runs)
    or abs(m.usd - p.usd) > 0.000001
