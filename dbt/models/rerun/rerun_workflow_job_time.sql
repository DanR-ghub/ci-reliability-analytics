with attempts as (
    select
        a.repository,
        a.workflow_id,
        a.run_id,
        a.run_attempt,
        a.initially_failed,
        a.has_job_listing,
        count(j.job_id) as job_rows,
        count(j.started_at) as rows_with_start,
        count(j.completed_at) as rows_with_end,
        count(*) filter (where j.started_at is not null and j.completed_at is not null) as rows_with_both_timestamps,
        count(*) filter (where j.start_attribution = 'started_in_attempt') as started_in_attempt_rows,
        count(*) filter (where j.start_attribution = 'carried_forward') as carried_forward_rows,
        count(*) filter (where j.start_attribution = 'unknown') as unknown_start_rows,
        count(*) filter (where j.duration_exclusion = 'nonterminal_status') as nonterminal_status_rows,
        count(*) filter (where j.duration_exclusion = 'ineligible_conclusion') as ineligible_conclusion_rows,
        count(*) filter (where j.duration_exclusion = 'missing_end') as missing_end_rows,
        count(*) filter (where j.duration_exclusion = 'nonpositive_duration') as nonpositive_duration_rows,
        count(j.job_execution_seconds) as eligible_job_rows,
        sum(j.job_execution_seconds) as job_execution_seconds
    from {{ ref('qualifying_rerun_attempts') }} as a
    left join {{ ref('rerun_job_outcomes') }} as j using (repository, workflow_id, run_id, run_attempt)
    group by all
)

select
    c.repository,
    c.workflow_id,
    count(a.run_id) as qualifying_rerun_attempts,
    count(*) filter (where a.has_job_listing) as rerun_attempts_with_listing,
    count(*) filter (where not a.has_job_listing) as rerun_attempts_missing_listing,
    count(*) filter (where a.has_job_listing and a.job_rows = 0) as rerun_attempts_with_empty_listing,
    coalesce(sum(a.job_rows), 0) as job_rows,
    coalesce(sum(a.rows_with_start), 0) as rows_with_start,
    coalesce(sum(a.rows_with_end), 0) as rows_with_end,
    coalesce(sum(a.rows_with_both_timestamps), 0) as rows_with_both_timestamps,
    coalesce(sum(a.started_in_attempt_rows), 0) as started_in_attempt_rows,
    coalesce(sum(a.carried_forward_rows), 0) as carried_forward_rows,
    coalesce(sum(a.unknown_start_rows), 0) as unknown_start_rows,
    coalesce(sum(a.nonterminal_status_rows), 0) as nonterminal_status_rows,
    coalesce(sum(a.ineligible_conclusion_rows), 0) as ineligible_conclusion_rows,
    coalesce(sum(a.missing_end_rows), 0) as missing_end_rows,
    coalesce(sum(a.nonpositive_duration_rows), 0) as nonpositive_duration_rows,
    coalesce(sum(a.eligible_job_rows), 0) as eligible_job_rows,
    coalesce(sum(a.job_rows - a.eligible_job_rows), 0) as excluded_job_rows,
    sum(a.job_execution_seconds) as job_execution_seconds,
    count(*) filter (where a.initially_failed) as rerun_attempts_after_initial_failure,
    coalesce(sum(a.eligible_job_rows) filter (where a.initially_failed), 0) as eligible_job_rows_after_initial_failure,
    sum(a.job_execution_seconds) filter (where a.initially_failed) as job_execution_seconds_after_initial_failure
from {{ source('rerun_input', 'cohorts') }} as c
left join attempts as a using (repository, workflow_id)
group by c.repository, c.workflow_id
