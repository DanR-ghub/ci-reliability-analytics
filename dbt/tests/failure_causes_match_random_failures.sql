{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- The causes of the last four weeks must add up to the random failures that the recommendations count, and every
-- cause that was read from a log must belong to a random failure.
with causes as (
    select repository, sum(failures) as failures from {{ ref('report_failure_causes') }} group by repository
),

jobs as (
    select repository, sum(recent_random_failures) as failures
    from {{ ref('rerun_random_failure_jobs') }}
    group by repository
)

select repository, c.failures as causes, j.failures as jobs
from causes as c
full join jobs as j using (repository)
where coalesce(c.failures, 0) <> coalesce(j.failures, 0)

union all

select repository, 1, 0
from {{ ref('stg_rerun__failure_causes') }} as s
anti join {{ ref('rerun_random_failure_cases') }} as f on f.repository = s.repository and f.failed_job_id = s.job_id and f.passed
semi join {{ ref('stg_rerun__runs') }} as r on r.repository = s.repository
