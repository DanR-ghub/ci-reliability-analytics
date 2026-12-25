{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Recommendations to fix a test that has not failed at random in the last week of the data, so it may already be fixed, or
-- that its project has fixed since the last failure.
-- The dates come straight from the logs, not from the model that decides whether a test still fails.
with named as (
    select repository, replace(recommendation, 'Fix this test first: ', '') as test
    from {{ ref('rerun_recommendations') }}
    where recommendation like 'Fix this test first: %'
),

failures as (
    select repository, created_at, unnest(tests) as test
    from {{ ref('rerun_random_failure_causes') }}
)

select n.repository, n.test, max(f.created_at) as last_failure
from named as n
join {{ ref('int_rerun_periods') }} as p using (repository)
left join failures as f on f.repository = n.repository and f.test = n.test
left join {{ ref('confirmed_fixes') }} as x on x.repository = n.repository and x.test = n.test
group by n.repository, n.test, p.window_end, x.fixed_at
having max(f.created_at) is null or max(f.created_at) < p.window_end - interval 7 day or max(f.created_at) < x.fixed_at
