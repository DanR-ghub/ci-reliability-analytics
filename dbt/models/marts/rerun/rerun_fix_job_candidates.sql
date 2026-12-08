-- Jobs with enough random failures for "Fix this job first". The shards of a job, such as "test prod (3/10)" or
-- "test (distributed, 2, 8, ...)", run parts of the same tests, so they count as one job. A job still fails at random
-- if its last four weeks have at least half the random failures of an average four weeks. This leaves out jobs that
-- were fixed, renamed, or removed.
with cases as (
    select
        f.repository,
        f.job_name,
        f.passed,
        r.created_at,
        regexp_replace(
            regexp_replace(f.job_name, '\s*\((shard )?\d+/\d+\)', '', 'g'),
            ', \d+, \d+(, |\))', '\1', 'g'
        ) as job_group
    from {{ ref('rerun_random_failure_cases') }} as f
    join {{ ref('rerun_run_outcomes') }} as r using (repository, run_id)
    where f.median_seconds >= 60
),

jobs as (
    select
        c.repository,
        c.job_group,
        count(distinct c.job_name) as shards,
        count(*) as failures_run_again,
        count(*) filter (where c.passed) as random_failures,
        count(*) filter (where c.passed and c.created_at >= p.window_end - interval 28 day) as recent_random_failures,
        max(c.created_at) filter (where c.passed) as last_random_failure,
        date_diff('day', p.window_start, p.window_end) / 7 as weeks
    from cases as c
    join {{ ref('int_rerun_periods') }} as p using (repository)
    group by c.repository, c.job_group, p.window_start, p.window_end
),

shares as (
    select *, random_failures / sum(random_failures) over (partition by repository) as share
    from jobs
)

select
    repository,
    job_group,
    shards,
    failures_run_again,
    random_failures,
    share,
    recent_random_failures,
    last_random_failure,
    recent_random_failures >= 0.5 * random_failures * 4 / weeks as still_failing
from shares
where random_failures >= 25 and share >= 0.1
