{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Counts again which jobs still fail at random, straight from the logs. A failure of the last four weeks counts unless
-- its log names tests and all of them are often failing tests that stayed quiet in the last week, or tests that their
-- project has fixed since they last failed.
with failures as (
    select c.repository, c.run_id, c.job_name, c.pull_request, c.created_at, c.tests, p.window_start, p.window_end
    from {{ ref('rerun_random_failure_causes') }} as c
    join {{ ref('int_rerun_periods') }} as p using (repository)
),

quiet_tests as (
    select repository, test
    from (select *, unnest(tests) as test from failures where created_at >= window_end - interval 28 day)
    group by repository, test
    having count(distinct run_id) >= 5 and count(distinct pull_request) >= 3
        and max(created_at) < any_value(window_end) - interval 7 day
    union
    select x.repository, x.test
    from {{ ref('confirmed_fixes') }} as x
    where not exists (
        select 1 from failures as f
        where f.repository = x.repository and list_contains(f.tests, x.test) and f.created_at >= x.fixed_at
    )
),

-- One row for each test that a log names, or a single row without a test.
named_tests as (
    select f.repository, f.run_id, f.job_name, q.test is not null as quiet
    from (
        select repository, run_id, job_name, unnest(case when len(tests) > 0 then tests else [null] end) as test
        from failures
    ) as f
    left join quiet_tests as q using (repository, test)
),

counted as (
    select f.repository, m.job_group,
        count(*) as random_failures,
        count(*) filter (where f.created_at >= f.window_end - interval 28 day and not n.all_quiet) as recent,
        any_value(date_diff('day', f.window_start, f.window_end)) as days
    from failures as f
    join (select repository, run_id, job_name, bool_and(quiet) as all_quiet from named_tests group by all) as n
        using (repository, run_id, job_name)
    join {{ ref('rerun_fix_job_candidates') }} as m
        on m.repository = f.repository
        and m.job_group = regexp_replace(
            regexp_replace(f.job_name, '\s*\((shard )?\d+/\d+\)', '', 'g'), ', \d+, \d+(, |\))', '\1', 'g')
    group by f.repository, m.job_group
)

select m.repository, m.job_group, m.still_failing, c.recent, c.random_failures
from {{ ref('rerun_fix_job_candidates') }} as m
left join counted as c using (repository, job_group)
where c.random_failures is distinct from m.random_failures
    or m.still_failing is distinct from (c.recent >= 25 or c.recent * c.days >= 14 * c.random_failures)
