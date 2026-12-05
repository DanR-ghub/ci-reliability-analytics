-- Jobs that failed and later passed in the same run, which means on the same commit.
select
    repository,
    workflow_id,
    job_name,
    count(*) as failures_run_again,
    count(*) filter (where passed) as random_failures,
    any_value(median_seconds) as median_seconds
from {{ ref('rerun_random_failure_cases') }}
group by all
