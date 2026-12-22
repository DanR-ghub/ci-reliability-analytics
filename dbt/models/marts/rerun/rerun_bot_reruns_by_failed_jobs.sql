-- First reruns that bots started, by what had failed in the first attempt. A workflow names its jobs "platform / build"
-- or "platform / test (...)". A failed build may be an error in the code, which a rerun does not fix.
with failed as (
    select
        repository,
        run_id,
        bool_or(regexp_matches(name, '/ build')) as build,
        bool_or(regexp_matches(name, '/ test')) as test
    from {{ ref('stg_rerun__failed_jobs') }}
    group by repository, run_id
),

job_time as (
    select repository, run_id, run_attempt, sum(job_execution_seconds) as seconds
    from {{ ref('rerun_job_outcomes') }}
    where start_attribution = 'started_in_attempt'
    group by repository, run_id, run_attempt
)

select
    r.repository,
    case
        when f.build and not f.test then 'builds'
        when f.test and not f.build then 'tests'
        when f.build and f.test then 'both'
        else 'other'
    end as failed_jobs,
    count(*) as reruns,
    count(*) filter (where r.conclusion = 'success') as successful_reruns,
    coalesce(sum(t.seconds) filter (where r.conclusion <> 'success'), 0) / 3600 as failed_hours
from {{ ref('reruns_after_failure') }} as r
left join failed as f using (repository, run_id)
left join job_time as t using (repository, run_id, run_attempt)
where r.by_bot and r.rerun_number = 1
group by all
