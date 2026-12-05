-- One row per project, with its name in the reports and the days its runs cover.
select
    k.repository,
    p.project,
    c.window_start::date as first_day,
    (c.window_end - interval 1 day)::date as last_day,
    k.observed_runs as listed_runs,
    not exists (
        from {{ ref('reruns_after_failure') }} as r
        where r.repository = k.repository and not r.has_job_listing
    ) as all_jobs_read
from {{ ref('rerun_workflow_kpis') }} as k
join {{ ref('stg_rerun__cohorts') }} as c using (repository, workflow_id)
join {{ ref('projects') }} as p using (repository)
