with totals as (
    select
        c.repository,
        c.workflow_id,
        c.window_start,
        c.window_end,
        c.attempt_start_cutoff,
        count(r.run_id) as observed_runs,
        count(*) filter (where r.eligibility = 'eligible') as eligible_runs,
        count(*) filter (where r.eligibility = 'not_completed_at_retrieval') as not_completed_runs,
        count(*) filter (where r.eligibility = 'incomplete_or_inconsistent_history') as incomplete_history_runs,
        count(*) filter (where r.eligibility = 'first_attempt_at_or_after_cutoff') as first_attempt_at_or_after_cutoff_runs,
        count(*) filter (where r.eligibility = 'unresolved_attempt_timing') as unresolved_timing_runs,
        count(*) filter (where r.eligibility = 'unresolved_attempt_outcome') as unresolved_outcome_runs,
        count(*) filter (where r.initially_failed) as initially_failed_runs,
        count(*) filter (where r.rerun_initial_failure) as rerun_initial_failures,
        count(*) filter (where r.recovered) as recovered_runs,
        coalesce(to_json(histogram(r.first_conclusion) filter (
            where r.eligibility = 'eligible' and not r.initially_failed
        )), '{}'::json) as non_failure_first_conclusions
    from {{ source('rerun_input', 'cohorts') }} as c
    left join {{ ref('rerun_run_outcomes') }} as r using (repository, workflow_id)
    group by all
)

select
    *,
    observed_runs - eligible_runs as excluded_runs,
    not_completed_runs + incomplete_history_runs + unresolved_timing_runs + unresolved_outcome_runs as unresolved_runs,
    rerun_initial_failures::double / nullif(initially_failed_runs, 0) as rerun_rate_after_initial_failure,
    recovered_runs::double / nullif(initially_failed_runs, 0) as recovery_rate_after_initial_failure,
    recovered_runs::double / nullif(rerun_initial_failures, 0) as recovery_rate_among_rerun_initial_failures
from totals
