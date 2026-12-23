-- Why jobs failed at random in the last four weeks of each project, and the test that failed most often.
-- It starts from the collected files and does not use the models of the report tables. rerun-causes.dax must match it.
with cases as (
    select
        f.repository,
        f.run_id,
        r.created_at,
        s.cause,
        s.pull_request,
        s.tests
    from analytics.rerun_random_failure_cases as f
    join analytics.rerun_run_outcomes as r using (repository, workflow_id, run_id)
    left join rerun_input.failure_causes as s on s.repository = f.repository and s.job_id = f.failed_job_id
    where f.passed
        and f.median_seconds >= 60
        and timezone('UTC', r.created_at) >= (
            select timezone('UTC', max(c.window_end)) - interval 28 day from rerun_input.cohorts as c where c.repository = f.repository
        )
),

tests as (
    select
        repository,
        test,
        count(distinct run_id) as runs,
        count(distinct pull_request) as pull_requests,
        max(created_at) as last_failure
    from (select repository, run_id, created_at, pull_request, unnest(tests) as test from cases)
    group by repository, test
    having runs >= 5 and pull_requests >= 3
),

causes as (
    select
        repository,
        nullif(count(*) filter (where cause = 'test'), 0) as tests,
        nullif(count(*) filter (where cause = 'download'), 0) as downloads,
        nullif(count(*) filter (where cause = 'machine'), 0) as lost_machines,
        nullif(count(*) filter (where cause = 'timeout'), 0) as time_limits,
        nullif(count(*) filter (where cause = 'unknown'), 0) as unknown,
        nullif(count(*) filter (where cause is null), 0) as no_log
    from cases
    group by repository
)

select
    c.*,
    nullif(count(t.test), 0) as named_tests,
    arg_max(t.test, (t.runs, t.pull_requests, t.last_failure)) as top_test,
    max(t.runs) as top_test_runs,
    arg_max(t.pull_requests, (t.runs, t.pull_requests, t.last_failure)) as top_test_pull_requests,
    arg_max(timezone('UTC', t.last_failure)::date, (t.runs, t.pull_requests, t.last_failure)) as top_test_last_day
from causes as c
left join tests as t using (repository)
group by all
order by c.repository;
