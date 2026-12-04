-- One row per rerun of a failed run, in order.
select
    q.repository,
    q.workflow_id,
    q.run_id,
    q.run_attempt,
    q.has_job_listing,
    a.by_bot,
    a.conclusion,
    row_number() over history as rerun_number,
    lag(a.conclusion, 1, 'failure') over history as previous_conclusion,
    first_value(a.by_bot) over history as first_rerun_by_bot
from {{ ref('qualifying_rerun_attempts') }} as q
join {{ source('rerun_input', 'attempts') }} as a using (repository, workflow_id, run_id, run_attempt)
where q.initially_failed
window history as (partition by q.repository, q.workflow_id, q.run_id order by q.run_attempt)
