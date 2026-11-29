with attempt_results as (
    select
        fixture,
        run_id,
        max(case when run_attempt = 1 then conclusion end) as first_conclusion,
        max(case when run_attempt > 1 and conclusion = 'success' then 1 else 0 end) as later_success
    from {{ source('pilot', 'attempts') }}
    group by fixture, run_id
)

select
    runs.fixture,
    runs.source_kind,
    runs.repository,
    runs.workflow_id,
    runs.run_id,
    runs.created_at as run_created_at,
    runs.latest_attempt,
    attempts.first_conclusion,
    case when attempts.first_conclusion = 'failure' then 1 else 0 end as initially_failed,
    case
        when attempts.first_conclusion = 'failure' and attempts.later_success = 1 then 1
        else 0
    end as recovered
from {{ source('pilot', 'runs') }} as runs
left join attempt_results as attempts
    on runs.fixture = attempts.fixture and runs.run_id = attempts.run_id
