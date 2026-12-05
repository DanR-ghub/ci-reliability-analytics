-- One row per job of a qualifying rerun, with its time when it can be measured.
with duration_review as (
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
    from {{ ref('int_rerun_jobs') }}
)

select
    *,
    case when duration_exclusion is null then epoch(completed_at - started_at)::bigint end
        as job_execution_seconds
from duration_review
