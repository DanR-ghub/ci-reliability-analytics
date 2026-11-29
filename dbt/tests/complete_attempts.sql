with coverage as (
    select
        runs.fixture,
        runs.run_id,
        runs.latest_attempt,
        count(attempts.run_attempt) as attempt_count,
        min(attempts.run_attempt) as first_attempt,
        max(attempts.run_attempt) as last_attempt
    from {{ source('pilot', 'runs') }} as runs
    left join {{ source('pilot', 'attempts') }} as attempts
        on runs.fixture = attempts.fixture and runs.run_id = attempts.run_id
    group by runs.fixture, runs.run_id, runs.latest_attempt
)

select fixture, run_id
from coverage
where attempt_count <> latest_attempt or first_attempt <> 1 or last_attempt <> latest_attempt
