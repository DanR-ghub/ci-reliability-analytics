with attempt_sequence as (
    select *,
        lag(run_started_at) over (partition by repository, workflow_id, run_id order by run_attempt)
            as previous_attempt_start
    from {{ source('rerun_input', 'attempts') }}
),

observations as (
    select
        r.repository,
        r.workflow_id,
        r.run_id,
        r.created_at,
        r.status as run_status,
        r.latest_attempt,
        c.attempt_start_cutoff,
        count(a.run_attempt) as observed_attempts,
        count(distinct a.run_attempt) as distinct_attempts,
        min(a.run_attempt) as lowest_attempt,
        max(a.run_attempt) as highest_attempt,
        max(a.run_started_at) filter (where a.run_attempt = 1) as first_started_at,
        -- GitHub reports these runs as failures, but no job ever started in them.
        max(if(u.run_id is null, a.conclusion, 'never_started')) filter (where a.run_attempt = 1) as first_conclusion,
        count(*) filter (
            where a.run_attempt is not null and (
                a.run_started_at is null
                or a.run_started_at < r.created_at
                or a.run_started_at < a.previous_attempt_start
            )
        ) as unresolved_starts,
        count(*) filter (where a.run_started_at >= c.attempt_start_cutoff) as late_attempts,
        count(*) filter (
            where a.run_started_at < c.attempt_start_cutoff
                and (
                    a.status is distinct from 'completed'
                    or not coalesce(a.conclusion in ('action_required', 'cancelled', 'failure', 'neutral',
                        'skipped', 'stale', 'startup_failure', 'success', 'timed_out'), false)
                    or (a.run_attempt = r.latest_attempt and a.conclusion is distinct from r.conclusion)
                )
        ) as unresolved_outcomes,
        count(*) filter (where a.run_attempt > 1 and a.run_started_at < c.attempt_start_cutoff) > 0
            as has_rerun,
        count(*) filter (
            where a.run_attempt > 1 and a.run_started_at < c.attempt_start_cutoff and a.conclusion = 'success'
        ) > 0 as has_later_success
    from {{ source('rerun_input', 'runs') }} as r
    join {{ source('rerun_input', 'cohorts') }} as c using (repository, workflow_id)
    left join attempt_sequence as a using (repository, workflow_id, run_id)
    left join {{ source('rerun_input', 'unstarted_runs') }} as u using (repository, run_id)
    where r.created_at >= c.window_start and r.created_at < c.window_end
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
    observed_attempts,
    late_attempts,
    first_conclusion,
    eligibility,
    case when eligibility = 'eligible' then first_conclusion = 'failure' else false end as initially_failed,
    initially_failed and has_rerun as rerun_initial_failure,
    initially_failed and has_later_success as recovered
from classified
