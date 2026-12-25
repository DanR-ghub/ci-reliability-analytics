{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Every test in the seed confirmed_fixes failed at random in its project before the fix, so that a typo in the name cannot
-- leave the test in the advice. Projects without logs in the data, as in the test fixtures, are not checked.
with failures as (
    select repository, created_at, unnest(tests) as test
    from {{ ref('rerun_random_failure_causes') }}
)

select x.repository, x.test
from {{ ref('confirmed_fixes') }} as x
where x.repository in (select repository from failures)
    and not exists (
        select 1 from failures as f
        where f.repository = x.repository and f.test = x.test and f.created_at < x.fixed_at
    )
