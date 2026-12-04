-- Time from the end of the failed first attempt to the end of the first successful rerun, per recovered run.
select
    o.repository,
    o.workflow_id,
    o.run_id,
    q.by_bot,
    date_diff('second', t.failed_at, t.green_at) as seconds_to_green,
    date_diff('second', t.failed_at, a.run_started_at) as seconds_before_successful_rerun
from {{ ref('rerun_run_outcomes') }} as o
join {{ source('rerun_input', 'recovery_times') }} as t using (repository, run_id)
join {{ source('rerun_input', 'attempts') }} as a
    on a.repository = o.repository and a.workflow_id = o.workflow_id
    and a.run_id = o.run_id and a.run_attempt = t.green_attempt
join {{ ref('reruns_after_failure') }} as q
    on q.repository = o.repository and q.workflow_id = o.workflow_id
    and q.run_id = o.run_id and q.run_attempt = t.green_attempt
where o.recovered
