{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- How often a test that has gone quiet fails at random again. On each Monday, it lists the tests as
-- rerun_random_failure_tests does and looks at the next four weeks. The last Monday leaves four full weeks in the data
-- up to December 13, 2026. The protocol gives the numbers.
with mondays as (
    select unnest(generate_series(timestamp '2026-10-12', timestamp '2026-11-16', interval 7 day)) as monday
),

failures as (
    select repository, run_id, pull_request, timezone('UTC', created_at) as created_at, unnest(tests) as test
    from {{ ref('rerun_random_failure_causes') }}
),

listed as (
    select monday, repository, test, max(created_at) as last_failure
    from failures
    join mondays on created_at >= monday - interval 28 day and created_at < monday
    group by all
    having count(distinct run_id) >= 5 and count(distinct pull_request) >= 3
)

select
    case
        when last_failure >= monday - interval 7 day then 'failed in the last week'
        when last_failure >= monday - interval 14 day then 'quiet for one to two weeks'
        else 'quiet for longer'
    end as before_monday,
    count(*) as cases,
    count(*) filter (where exists (
        select 1 from failures as f
        where f.repository = l.repository and f.test = l.test
            and f.created_at >= monday and f.created_at < monday + interval 28 day
    )) as failed_again
from listed as l
group by before_monday
order by before_monday
