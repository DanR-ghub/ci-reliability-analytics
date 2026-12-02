with classified as (
    select
        a.repository,
        a.workflow_id,
        a.run_id,
        a.run_attempt,
        a.initially_failed,
        a.attempt_started_at,
        j.job_id,
        j.status,
        j.conclusion,
        j.started_at,
        j.completed_at,
        case
            when j.started_at is null or j.started_at < a.run_created_at then 'unknown'
            when j.started_at < a.attempt_started_at then 'carried_forward'
            else 'started_in_attempt'
        end as start_attribution
    from {{ ref('qualifying_rerun_attempts') }} as a
    join {{ source('rerun_input', 'jobs') }} as j using (repository, workflow_id, run_id, run_attempt)
),

duration_review as (
    select
        *,
        case
            when start_attribution <> 'started_in_attempt' then start_attribution
            when status is distinct from 'completed' then 'nonterminal_status'
            when not coalesce(conclusion in ('success', 'failure', 'cancelled', 'timed_out'), false)
                then 'ineligible_conclusion'
            when completed_at is null then 'missing_end'
            when completed_at <= started_at then 'nonpositive_duration'
        end as duration_exclusion
    from classified
)

select
    *,
    case when duration_exclusion is null then epoch(completed_at - started_at)::bigint end
        as job_execution_seconds
from duration_review
