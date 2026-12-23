-- One row per project, with its name in the reports and the days its runs cover.
select
    k.repository,
    p.project,
    c.window_start::date as first_day,
    (c.window_end - interval 1 day)::date as last_day,
    c.last_complete_month,
    -- The cost month: the last complete month of the data, the same for every project.
    max(c.last_complete_month) over () as cost_month,
    c.last_complete_month >= max(c.last_complete_month) over () as has_cost_month,
    k.observed_runs as listed_runs,
    -- More than the listed runs only for a project whose folders hold a sample of its runs. Folders from before
    -- the weekly refresh do not record the count, and they hold every run of their window.
    (
        select sum(coalesce(w.listed_runs, (
            select count(*)
            from {{ ref('stg_rerun__runs') }} as r
            where r.repository = w.repository and r.workflow_id = w.workflow_id
                and r.created_at >= w.window_start and r.created_at < w.window_end
        )))
        from {{ ref('stg_rerun__cohorts') }} as w
        where w.repository = k.repository and w.workflow_id = k.workflow_id
    )::bigint as runs_on_github,
    not exists (
        from {{ ref('reruns_after_failure') }} as r
        where r.repository = k.repository and not r.has_job_listing
    ) as all_jobs_read,
    -- The reports divide the runs by this number for the interval of the recovery, for the project and for each month.
    i.times_fewer_runs as recovery_times_fewer_runs
from {{ ref('rerun_workflow_kpis') }} as k
join {{ ref('int_rerun_periods') }} as c using (repository, workflow_id)
join {{ ref('projects') }} as p using (repository)
left join {{ ref('rerun_rate_intervals') }} as i on i.repository = k.repository and i.share = 'recovery'
