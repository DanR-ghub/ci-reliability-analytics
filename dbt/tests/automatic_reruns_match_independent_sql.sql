{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Recalculates the saved waiting time and the extra job time from the source tables.
with saved as (
    select t.repository, count(*) as sooner_runs, median(epoch(a.run_started_at - t.failed_at)) as seconds_saved
    from {{ source('rerun_input', 'recovery_times') }} as t
    join {{ source('rerun_input', 'attempts') }} as a using (repository, run_id)
    where t.green_attempt = 2 and a.run_attempt = 2 and not a.by_bot
    group by t.repository
),

failed as (
    select r.repository, c.window_start, r.run_id, r.rerun_initial_failure, coalesce(sum(f.seconds), 0) as seconds
    from {{ ref('rerun_run_outcomes') }} as r
    join {{ source('rerun_input', 'cohorts') }} as c
        on c.repository = r.repository and c.workflow_id = r.workflow_id
        and r.created_at >= c.window_start and r.created_at < c.window_end
    left join {{ source('rerun_input', 'failed_jobs') }} as f on f.repository = r.repository and f.run_id = r.run_id
    where r.initially_failed
    group by all
),

partial as (
    select distinct j.repository, j.run_id
    from {{ source('rerun_input', 'jobs') }} as j
    join {{ source('rerun_input', 'attempts') }} as a using (repository, workflow_id, run_id, run_attempt)
    join {{ ref('rerun_run_outcomes') }} as r using (repository, workflow_id, run_id)
    where j.run_attempt = 2 and j.started_at >= r.created_at and j.started_at < a.run_started_at
),

-- A partial rerun counts only if it started a job. A rerun cancelled before any job started says nothing about
-- what a rerun costs.
rerun_jobs as (
    select r.repository, r.run_id, sum(epoch(j.completed_at - j.started_at)) as seconds
    from {{ ref('rerun_run_outcomes') }} as r
    join {{ source('rerun_input', 'attempts') }} as a using (repository, workflow_id, run_id)
    join {{ source('rerun_input', 'jobs') }} as j using (repository, workflow_id, run_id, run_attempt)
    where r.rerun_initial_failure and a.run_attempt = 2
        and j.started_at >= greatest(a.run_started_at, r.created_at) and j.completed_at > j.started_at
        and j.status = 'completed' and j.conclusion in ('success', 'failure', 'cancelled', 'timed_out')
        and r.run_id in (select run_id from partial)
    group by r.repository, r.run_id
),

rerun_time as (
    select repository, sum(seconds) as seconds
    from rerun_jobs
    group by repository
),

-- The failed job time of the unrepeated failures, estimated from the sample of each window.
unrepeated as (
    select repository, sum(failures * seconds) as seconds
    from (
        select f.repository, f.window_start, count(*) as failures, avg(f.seconds) filter (where s.sampled) as seconds
        from failed as f
        left join {{ ref('int_rerun_unrepeated_failures') }} as s using (repository, run_id)
        where not f.rerun_initial_failure
        group by all
    )
    group by repository
),

extra as (
    select
        f.repository,
        any_value(u.seconds) * any_value(t.seconds)
            / sum(f.seconds) filter (where f.rerun_initial_failure and p.run_id is not null) / 3600 as job_hours
    from failed as f
    left join rerun_jobs as p using (repository, run_id)
    join unrepeated as u using (repository)
    join rerun_time as t using (repository)
    group by f.repository
)

select m.repository, m.sooner_runs, s.sooner_runs, m.extra_job_hours, e.job_hours
from {{ ref('rerun_automatic_reruns') }} as m
left join saved as s using (repository)
left join extra as e using (repository)
where m.sooner_runs is distinct from s.sooner_runs
    or abs(m.median_seconds_saved - s.seconds_saved) > 1
    or coalesce(abs(m.extra_job_hours - e.job_hours) > 0.01, true)
