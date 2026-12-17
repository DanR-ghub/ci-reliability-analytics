-- Why each job that failed at random had failed, from the log of its first failure. Jobs under a minute are left out,
-- as in rerun_random_failure_jobs. GitHub keeps logs for 90 days, so older failures have the cause "no log".
select
    f.repository,
    f.run_id,
    f.job_name,
    f.failed_job_id as job_id,
    r.created_at,
    r.created_at >= p.window_end - interval 28 day as recent,
    coalesce(c.cause, 'no log') as cause,
    c.pull_request,
    coalesce(c.failed_tests, 0) as failed_tests,
    coalesce(c.tests, []) as tests
from {{ ref('rerun_random_failure_cases') }} as f
join {{ ref('rerun_run_outcomes') }} as r using (repository, workflow_id, run_id)
join {{ ref('int_rerun_periods') }} as p using (repository, workflow_id)
left join {{ ref('stg_rerun__failure_causes') }} as c on c.repository = f.repository and c.job_id = f.failed_job_id
where f.passed and f.median_seconds >= 60
