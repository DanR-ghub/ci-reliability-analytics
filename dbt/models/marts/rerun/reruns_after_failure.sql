-- One row per rerun of a failed run, in order.
select
    repository,
    workflow_id,
    run_id,
    run_attempt,
    has_job_listing,
    by_bot,
    conclusion,
    row_number() over history as rerun_number,
    lag(conclusion, 1, 'failure') over history as previous_conclusion,
    coalesce(bool_and(conclusion = 'failure') over (history rows between unbounded preceding and 1 preceding), true) as failed_before,
    first_value(by_bot) over history as first_rerun_by_bot
from {{ ref('int_rerun_qualifying_attempts') }}
where initially_failed
window history as (partition by repository, workflow_id, run_id order by run_attempt)
