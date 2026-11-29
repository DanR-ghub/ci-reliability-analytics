select attempts.fixture, attempts.run_id
from {{ source('pilot', 'attempts') }} as attempts
left join {{ source('pilot', 'runs') }} as runs
    on attempts.fixture = runs.fixture and attempts.run_id = runs.run_id
where runs.run_id is null

union all

select jobs.fixture, jobs.run_id
from {{ source('pilot', 'jobs') }} as jobs
left join {{ source('pilot', 'attempts') }} as attempts
    on jobs.fixture = attempts.fixture
    and jobs.run_id = attempts.run_id
    and jobs.run_attempt = attempts.run_attempt
where attempts.run_id is null
