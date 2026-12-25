-- Tests that their project has fixed, from the seed confirmed_fixes, and that have not failed at random since. A failure in
-- a run created after the fix takes the test off this list, so the advice can name it again.
select
    f.repository,
    f.test,
    f.fixed_at,
    f.link,
    max(c.created_at) as last_failure,
    bool_or(c.recent) as recent
from {{ ref('confirmed_fixes') }} as f
join (
    select repository, created_at, recent, unnest(tests) as test
    from {{ ref('rerun_random_failure_causes') }}
) as c using (repository, test)
group by f.repository, f.test, f.fixed_at, f.link
having max(c.created_at) < f.fixed_at
