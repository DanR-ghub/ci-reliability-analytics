-- Jobs with enough random failures for "Fix this job first". A job still fails at random if its last four weeks have
-- at least 25 random failures or half those of an average four weeks. This leaves out jobs that were fixed, renamed, or
-- removed. Failures that come only from tests that have stopped failing do not count here, because they may be fixed too.
with shares as (
    select *, random_failures / sum(random_failures) over (partition by repository) as share
    from {{ ref('rerun_random_failure_jobs') }}
)

select
    repository,
    job_group,
    shards,
    failures_run_again,
    random_failures,
    share,
    recent_random_failures,
    recent_without_stopped_tests,
    last_random_failure,
    recent_without_stopped_tests >= least(25, 0.5 * random_failures * 4 / weeks) as still_failing
from shares
where random_failures >= 25 and share >= 0.1
