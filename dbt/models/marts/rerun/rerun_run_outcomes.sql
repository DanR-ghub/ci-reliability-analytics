-- One row per run in the window of its workflow, with whether it failed, was rerun, and turned green.
select
    repository,
    workflow_id,
    run_id,
    created_at,
    observed_attempts,
    late_attempts,
    first_conclusion,
    eligibility,
    initially_failed,
    rerun_initial_failure,
    recovered,
    has_rerun,
    has_later_success
from {{ ref('int_rerun_runs') }}
