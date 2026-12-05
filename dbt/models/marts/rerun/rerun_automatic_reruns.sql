-- What one automatic rerun after every failure would save and cost, for three assumptions about the failures nobody reran.
with first_reruns as (
    select
        q.repository,
        q.run_id,
        q.run_attempt,
        q.by_bot,
        q.conclusion = 'success' as succeeded,
        case when not q.by_bot and q.conclusion = 'success' then t.seconds_before_successful_rerun end as seconds_saved
    from {{ ref('reruns_after_failure') }} as q
    left join {{ ref('rerun_recovery_times') }} as t using (repository, run_id)
    where q.rerun_number = 1
),

failed_jobs as (
    select repository, run_id, sum(seconds) as seconds
    from {{ ref('stg_rerun__failed_jobs') }}
    group by all
),

-- Reruns that kept jobs from the previous attempt started only the failed jobs and the jobs that depend on them.
partial_reruns as (
    select distinct repository, run_id, run_attempt
    from {{ ref('rerun_job_outcomes') }}
    where start_attribution = 'carried_forward'
),

rerun_jobs as (
    select repository, run_id, run_attempt, sum(job_execution_seconds) as seconds, sum(usd) as usd
    from {{ ref('rerun_job_costs') }}
    semi join partial_reruns using (repository, run_id, run_attempt)
    group by all
),

repeated as (
    select
        f.repository,
        avg(f.by_bot::integer) as bot_share,
        avg(f.succeeded::integer) filter (where not f.by_bot) as success_rate,
        count(f.seconds_saved) as sooner_runs,
        median(f.seconds_saved) as median_seconds_saved,
        -- Job time and cost of a partial rerun for each second of job time that failed before it.
        sum(r.seconds) / sum(j.seconds) filter (where r.run_id is not null) as seconds_ratio,
        sum(r.usd) / sum(j.seconds) filter (where r.run_id is not null) as usd_ratio
    from first_reruns as f
    left join rerun_jobs as r using (repository, run_id, run_attempt)
    left join failed_jobs as j using (repository, run_id)
    group by f.repository
),

-- The failed job time of the sample of each window, scaled up to all unrepeated failures of that window.
-- Each window is scaled up on its own, because its sample covers a different share of its failures.
unrepeated_by_window as (
    select
        u.repository,
        u.workflow_id,
        u.window_start,
        count(*) as failures,
        avg(coalesce(j.seconds, 0)) filter (where u.sampled) as failed_seconds
    from {{ ref('int_rerun_unrepeated_failures') }} as u
    left join failed_jobs as j using (repository, run_id)
    group by all
),

unrepeated as (
    select
        repository,
        workflow_id,
        sum(failures)::bigint as failures,
        sum(failures * failed_seconds) as failed_seconds
    from unrepeated_by_window
    group by all
)

select
    u.repository,
    u.workflow_id,
    a.assumption,
    date_diff('day', p.window_start, p.window_end) / 7 as weeks,
    r.sooner_runs,
    r.median_seconds_saved,
    u.failures as unrepeated_failures,
    u.failures * r.success_rate * a.share as extra_green_runs,
    u.failed_seconds * r.seconds_ratio / 3600 as extra_job_hours,
    u.failed_seconds * r.usd_ratio as extra_usd
from unrepeated as u
join repeated as r using (repository)
join {{ ref('int_rerun_periods') }} as p using (repository, workflow_id)
cross join (values ('never pass', 0.0), ('pass half as often', 0.5), ('pass as often', 1.0)) as a(assumption, share)
where r.bot_share < 0.5
