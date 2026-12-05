-- The failed first attempt and every rerun of each failed run that was rerun. Rerun 0 is the first attempt.
select
    a.run_id || '/' || a.run_attempt as rerun_key,
    a.repository,
    a.run_id,
    coalesce(r.rerun_number, 0) as rerun,
    a.run_started_at as started_at,
    case
        when r.run_id is null then 'Pull request'
        when r.by_bot then 'Bot'
        when not r.by_bot then 'Person'
    end as started_by,
    {{ readable('a.conclusion') }} as result,
    {{ readable('r.previous_conclusion') }} as previous_result
from {{ ref('stg_rerun__attempts') }} as a
join {{ ref('rerun_run_outcomes') }} as o using (repository, workflow_id, run_id)
left join {{ ref('reruns_after_failure') }} as r using (repository, workflow_id, run_id, run_attempt)
where o.rerun_initial_failure and (r.run_id is not null or a.run_attempt = 1)
