{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

with cohort_runs as (
    select r.*, c.attempt_start_cutoff
    from {{ source('rerun_input', 'runs') }} as r
    join {{ source('rerun_input', 'cohorts') }} as c using (repository, workflow_id)
    where r.created_at >= c.window_start and r.created_at < c.window_end
),

-- Failed runs in which only jobs of the seed ci_gates failed, which stop CI on purpose.
gate_runs as (
    select f.run_id
    from {{ source('rerun_input', 'failed_jobs') }} as f
    join {{ source('rerun_input', 'runs') }} as r using (repository, run_id)
    group by f.run_id
    having count(*) = count(*) filter (where exists (
        select 1 from {{ ref('ci_gates') }} as g
        where g.repository = f.repository and g.job = f.name and g.since <= r.created_at
    ))
),

attempt_lists as (
    select
        r.repository,
        r.workflow_id,
        r.run_id,
        list(a.run_attempt::bigint order by a.run_attempt) as numbers,
        list(a.run_started_at order by a.run_attempt) as starts
    from cohort_runs as r
    join {{ source('rerun_input', 'attempts') }} as a using (repository, workflow_id, run_id)
    group by r.repository, r.workflow_id, r.run_id
),

eligible as (
    select
        r.repository,
        r.workflow_id,
        r.run_id,
        first_attempt.conclusion = 'failure'
            and r.run_id not in (select run_id from {{ source('rerun_input', 'unstarted_runs') }})
            and r.run_id not in (select run_id from gate_runs) as failed,
        exists (
            select 1
            from {{ source('rerun_input', 'attempts') }} as rerun
            where rerun.repository = r.repository and rerun.workflow_id = r.workflow_id
                and rerun.run_id = r.run_id and rerun.run_attempt > 1
                and rerun.run_started_at < r.attempt_start_cutoff
        ) as rerun,
        exists (
            select 1
            from {{ source('rerun_input', 'attempts') }} as passing
            where passing.repository = r.repository and passing.workflow_id = r.workflow_id
                and passing.run_id = r.run_id and passing.run_attempt > 1
                and passing.run_started_at < r.attempt_start_cutoff and passing.conclusion = 'success'
        ) as recovered
    from cohort_runs as r
    join attempt_lists as history using (repository, workflow_id, run_id)
    join {{ source('rerun_input', 'attempts') }} as first_attempt
        using (repository, workflow_id, run_id)
    where r.status = 'completed' and r.latest_attempt > 0
        and history.numbers = range(1, r.latest_attempt::bigint + 1)
        and history.starts = list_sort(history.starts)
        and first_attempt.run_attempt = 1 and first_attempt.run_started_at < r.attempt_start_cutoff
        and not exists (
            select 1
            from {{ source('rerun_input', 'attempts') }} as unresolved
            where unresolved.repository = r.repository and unresolved.workflow_id = r.workflow_id
                and unresolved.run_id = r.run_id
                and (
                    unresolved.run_started_at is null or unresolved.run_started_at < r.created_at
                    or (unresolved.run_started_at < r.attempt_start_cutoff and (
                        unresolved.status is distinct from 'completed'
                        or unresolved.conclusion is null
                        or unresolved.conclusion not in ('action_required', 'cancelled', 'failure', 'neutral',
                            'skipped', 'stale', 'startup_failure', 'success', 'timed_out')
                        or (unresolved.run_attempt = r.latest_attempt and unresolved.conclusion is distinct from r.conclusion)
                    ))
                )
        )
),

independent as (
    select
        c.repository,
        c.workflow_id,
        count(r.run_id) as observed,
        count(e.run_id) as eligible,
        count(case when e.failed then 1 end) as failed,
        count(case when e.failed and e.rerun then 1 end) as rerun_failed,
        count(case when e.failed and e.recovered then 1 end) as recovered
    from (select distinct repository, workflow_id from {{ source('rerun_input', 'cohorts') }}) as c
    left join cohort_runs as r using (repository, workflow_id)
    left join eligible as e using (repository, workflow_id, run_id)
    group by c.repository, c.workflow_id
)

select repository, workflow_id
from independent as expected
full outer join {{ ref('rerun_workflow_kpis') }} as modeled using (repository, workflow_id)
where modeled.observed_runs is distinct from expected.observed
    or modeled.eligible_runs is distinct from expected.eligible
    or modeled.excluded_runs is distinct from expected.observed - expected.eligible
    or modeled.initially_failed_runs is distinct from expected.failed
    or modeled.rerun_initial_failures is distinct from expected.rerun_failed
    or modeled.recovered_runs is distinct from expected.recovered
    or modeled.rerun_rate_after_initial_failure is distinct from expected.rerun_failed / nullif(expected.failed, 0)
    or modeled.recovery_rate_after_initial_failure is distinct from expected.recovered / nullif(expected.failed, 0)
    or modeled.recovery_rate_among_rerun_initial_failures is distinct from expected.recovered / nullif(expected.rerun_failed, 0)
