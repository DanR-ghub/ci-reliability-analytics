-- The tests that failed at random most often in the last four weeks. A test needs at least 5 runs of at least 3 pull
-- requests, because a test that is broken in one pull request can look random.
with failures as (
    select repository, run_id, pull_request, created_at, unnest(tests) as test
    from {{ ref('rerun_random_failure_causes') }}
    where recent
)

select
    repository,
    test,
    count(distinct run_id) as failed_runs,
    count(distinct pull_request) as pull_requests,
    max(created_at) as last_failure,
    row_number() over (
        partition by repository
        order by count(distinct run_id) desc, count(distinct pull_request) desc, max(created_at) desc, test
    ) as rank
from failures
group by repository, test
having count(distinct run_id) >= 5 and count(distinct pull_request) >= 3
