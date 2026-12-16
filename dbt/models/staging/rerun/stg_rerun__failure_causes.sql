-- Why each job that failed at random had failed, read from its log. A job without a row had no log left.
select
    repository,
    run_id,
    job_id,
    cause,
    pull_request,
    failed_tests,
    tests
from {{ source('rerun_input', 'failure_causes') }}
