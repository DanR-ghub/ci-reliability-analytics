-- Why jobs failed at random in the last four weeks of each project. A cause without failures has no row.
select
    repository,
    case cause
        when 'test' then 'Test'
        when 'download' then 'Download or other server'
        when 'machine' then 'Lost machine'
        when 'timeout' then 'Time limit'
        when 'unknown' then 'Unknown'
        when 'no log' then 'No log'
    end as cause,
    case cause
        when 'test' then 1
        when 'download' then 2
        when 'machine' then 3
        when 'timeout' then 4
        when 'unknown' then 5
        when 'no log' then 6
    end as position,
    count(*) as failures
from {{ ref('rerun_random_failure_causes') }}
where recent
group by repository, cause
