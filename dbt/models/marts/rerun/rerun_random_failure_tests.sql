-- The tests that failed at random most often in the last four weeks. A test needs at least 5 runs of at least 3 pull
-- requests, because a test that is broken in one pull request can look random. A test still fails if it did in the last
-- week and its project has not fixed it since. One that stopped stays in the list, but no advice counts on it.
with failures as (
    select c.repository, c.run_id, c.pull_request, c.created_at, p.window_end, unnest(c.tests) as test
    from {{ ref('rerun_random_failure_causes') }} as c
    join {{ ref('int_rerun_periods') }} as p using (repository)
    where c.recent
)

select
    repository,
    test,
    count(distinct run_id) as failed_runs,
    count(distinct pull_request) as pull_requests,
    max(created_at) as last_failure,
    max(created_at) >= any_value(window_end) - interval 7 day
        and (repository, test) not in (select (repository, test) from {{ ref('rerun_fixed_tests') }}) as still_failing,
    row_number() over (
        partition by repository
        order by count(distinct run_id) desc, count(distinct pull_request) desc, max(created_at) desc, test
    ) as rank
from failures
group by repository, test
having count(distinct run_id) >= 5 and count(distinct pull_request) >= 3
