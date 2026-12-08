-- Every run created in one of the windows of its workflow, checked for a complete history.
-- Only eligible runs count in the results. The other values of eligibility say why a run was left out.
with gate_failures as (
    -- Failed runs whose first attempt failed only in jobs that stop CI on purpose, listed in the seed ci_gates.
    select f.repository, f.run_id
    from {{ ref('stg_rerun__failed_jobs') }} as f
    join {{ ref('stg_rerun__runs') }} as r using (repository, run_id)
    left join {{ ref('ci_gates') }} as g
        on g.repository = f.repository and g.job = f.name and r.created_at >= g.since
    group by f.repository, f.run_id
    having bool_and(g.job is not null)
),

observations as (
    select
        r.repository,
        r.workflow_id,
        r.run_id,
        r.created_at,
        r.status as run_status,
        r.latest_attempt,
        w.window_start,
        w.attempt_start_cutoff,
        count(a.run_attempt) as observed_attempts,
        count(distinct a.run_attempt) as distinct_attempts,
        min(a.run_attempt) as lowest_attempt,
        max(a.run_attempt) as highest_attempt,
        max(a.run_started_at) filter (where a.run_attempt = 1) as first_started_at,
        -- GitHub reports these runs as failures, but no job ever started in them, or only a job that stops CI on purpose
        -- failed.
        max(case
            when u.run_id is not null then 'never_started'
            when gf.run_id is not null then 'stopped_by_gate'
            else a.conclusion
        end) filter (where a.run_attempt = 1) as first_conclusion,
        count(*) filter (
            where a.run_attempt is not null and (
                a.run_started_at is null
                or a.run_started_at < r.created_at
                or a.run_started_at < a.previous_attempt_start
            )
        ) as unresolved_starts,
        count(*) filter (where a.run_started_at >= w.attempt_start_cutoff) as late_attempts,
        count(*) filter (
            where a.started_before_cutoff
                and (
                    a.status is distinct from 'completed'
                    or not coalesce(a.conclusion in ('action_required', 'cancelled', 'failure', 'neutral',
                        'skipped', 'stale', 'startup_failure', 'success', 'timed_out'), false)
                    or (a.run_attempt = r.latest_attempt and a.conclusion is distinct from r.conclusion)
                )
        ) as unresolved_outcomes,
        count(*) filter (where a.run_attempt > 1 and a.started_before_cutoff) > 0 as has_rerun,
        count(*) filter (where a.run_attempt > 1 and a.started_before_cutoff and a.conclusion = 'success') > 0
            as has_later_success
    from {{ ref('stg_rerun__runs') }} as r
    join {{ ref('int_rerun_run_windows') }} as w using (repository, workflow_id, run_id)
    left join {{ ref('int_rerun_attempts') }} as a using (repository, workflow_id, run_id)
    left join {{ ref('stg_rerun__unstarted_runs') }} as u using (repository, run_id)
    left join gate_failures as gf using (repository, run_id)
    group by all
),

classified as (
    select
        *,
        case
            when run_status is distinct from 'completed' then 'not_completed_at_retrieval'
            when coalesce(latest_attempt, 0) < 1
                or observed_attempts <> latest_attempt
                or distinct_attempts <> latest_attempt
                or lowest_attempt <> 1
                or highest_attempt <> latest_attempt then 'incomplete_or_inconsistent_history'
            when unresolved_starts > 0 then 'unresolved_attempt_timing'
            when first_started_at >= attempt_start_cutoff then 'first_attempt_at_or_after_cutoff'
            when unresolved_outcomes > 0 then 'unresolved_attempt_outcome'
            else 'eligible'
        end as eligibility
    from observations
)

select
    repository,
    workflow_id,
    run_id,
    created_at,
    window_start,
    observed_attempts,
    late_attempts,
    first_conclusion,
    eligibility,
    case when eligibility = 'eligible' then first_conclusion = 'failure' else false end as initially_failed,
    initially_failed and has_rerun as rerun_initial_failure,
    initially_failed and has_later_success as recovered,
    -- Also for the runs that do not count as failed, to show what leaving them out changes.
    has_rerun,
    has_later_success
from classified
