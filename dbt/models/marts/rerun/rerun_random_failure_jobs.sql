-- Random failures of each job. The shards of a job, such as "test prod (3/10)" or "test (distributed, 2, 8, ...)",
-- run parts of the same tests, so they count as one job.
with stopped_tests as (
    select repository, list(test) as tests
    from (
        select repository, test from {{ ref('rerun_random_failure_tests') }} where not still_failing
        union
        select repository, test from {{ ref('rerun_fixed_tests') }}
    )
    group by repository
),

cases as (
    select
        f.repository,
        f.job_name,
        f.passed,
        r.created_at,
        regexp_replace(
            regexp_replace(f.job_name, '\s*\((shard )?\d+/\d+\)', '', 'g'),
            ', \d+, \d+(, |\))', '\1', 'g'
        ) as job_group,
        -- Every test that the log names has stopped failing since.
        coalesce(len(c.tests) > 0 and list_has_all(s.tests, c.tests), false) as only_stopped_tests
    from {{ ref('rerun_random_failure_cases') }} as f
    join {{ ref('rerun_run_outcomes') }} as r using (repository, run_id)
    left join {{ ref('rerun_random_failure_causes') }} as c
        on c.repository = f.repository and c.run_id = f.run_id and c.job_name = f.job_name
    left join stopped_tests as s on s.repository = f.repository
    where f.median_seconds >= 60
)

select
    c.repository,
    c.job_group,
    count(distinct c.job_name) as shards,
    count(*) as failures_run_again,
    count(*) filter (where c.passed) as random_failures,
    count(*) filter (where c.passed and c.created_at >= p.window_end - interval 28 day) as recent_random_failures,
    count(*) filter (
        where c.passed and c.created_at >= p.window_end - interval 28 day and not c.only_stopped_tests
    ) as recent_without_stopped_tests,
    max(c.created_at) filter (where c.passed) as last_random_failure,
    date_diff('day', p.window_start, p.window_end) / 7 as weeks
from cases as c
join {{ ref('int_rerun_periods') }} as p using (repository)
group by c.repository, c.job_group, p.window_start, p.window_end
