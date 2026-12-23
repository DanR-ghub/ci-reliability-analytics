{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Counts the first reruns of bots after a failed build and after a failed test again, from the source tables.
with first_reruns as (
    select a.repository, a.run_id, arg_min(a.conclusion, a.run_attempt) as conclusion, arg_min(a.by_bot, a.run_attempt) as by_bot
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
        f.repository,
        case
            when exists (
                select 1 from {{ source('rerun_input', 'failed_jobs') }} as j
                where j.repository = f.repository and j.run_id = f.run_id and contains(j.name, '/ build')
            ) then 'builds'
            else 'tests'
        end as failed_jobs,
        count(*) as reruns,
        count(*) filter (where f.conclusion = 'success') as successful_reruns
    from first_reruns as f
    where f.by_bot
        and (
            select count(distinct contains(j.name, '/ build')) = 1
            from {{ source('rerun_input', 'failed_jobs') }} as j
            where j.repository = f.repository and j.run_id = f.run_id
                and (contains(j.name, '/ build') or contains(j.name, '/ test'))
        )
    group by all
)

select repository, failed_jobs
from expected as e
full outer join (
    select * from {{ ref('rerun_bot_reruns_by_failed_jobs') }} where failed_jobs in ('builds', 'tests')
) as m using (repository, failed_jobs)
where e.reruns is distinct from m.reruns or e.successful_reruns is distinct from m.successful_reruns
