with cases(case_name, repository, selected_run) as (
    values
        ('01 TypeScript', 'microsoft/typescript', null::bigint),
        ('02 Guava', 'google/guava', null),
        ('03 Docker Compose', 'docker/compose', null),
        ('04 Docker recovery trace', 'docker/compose', 37902896379),
        ('05 TypeScript no failure', 'microsoft/typescript', 36364176230),
        ('06 Empty run selection', 'google/guava', 0)
),

selected_runs as (
    select c.case_name, r.*
    from cases c
    join analytics.rerun_run_outcomes r on c.repository = r.repository
        and (c.selected_run is null or c.selected_run = r.run_id)
),

run_totals as (
    select case_name,
        count(*) as listed_runs,
        count(*) filter (where eligibility = 'eligible') as eligible_runs,
        count(*) filter (where initially_failed) as initial_failures,
        count(*) filter (where rerun_initial_failure) as rerun_initial_failures,
        count(*) filter (where recovered) as recovered_runs
    from selected_runs
    group by case_name
),

qualifying_attempts as (
    select r.case_name, a.*
    from selected_runs r
    join rerun_input.attempts a using (repository, workflow_id, run_id)
    join rerun_input.cohorts c using (repository, workflow_id)
    where r.eligibility = 'eligible'
      and a.run_attempt > 1
      and a.run_started_at < c.attempt_start_cutoff
),

job_listing_keys as (
    select distinct repository, workflow_id, run_id, run_attempt
    from rerun_input.jobs
),

attempt_totals as (
    select a.case_name,
        count(*) as rerun_attempts,
        count(*) filter (where not a.has_job_listing) as missing_listings,
        count(*) filter (where a.has_job_listing and j.run_id is null) as empty_listings
    from qualifying_attempts a
    left join job_listing_keys j using (repository, workflow_id, run_id, run_attempt)
    group by a.case_name
),

job_totals as (
    select r.case_name,
        count(*) as rerun_job_rows,
        count(*) filter (where j.started_at is not null and j.completed_at is not null) as both_timestamps,
        count(j.job_execution_seconds) as timed_job_rows,
        sum(j.job_execution_seconds) as job_seconds,
        sum(j.job_execution_seconds) filter (where r.initially_failed) as job_seconds_after_failure
    from selected_runs r
    join analytics.rerun_job_outcomes j using (repository, workflow_id, run_id)
    group by r.case_name
)

select c.case_name,
    coalesce(r.listed_runs, 0) as listed_runs,
    coalesce(r.eligible_runs, 0) as eligible_runs,
    coalesce(r.initial_failures, 0) as initial_failures,
    coalesce(r.rerun_initial_failures, 0) as rerun_initial_failures,
    coalesce(r.recovered_runs, 0) as recovered_runs,
    r.rerun_initial_failures::double / nullif(r.initial_failures, 0) as rerun_rate,
    r.recovered_runs::double / nullif(r.initial_failures, 0) as recovery_rate,
    r.recovered_runs::double / nullif(r.rerun_initial_failures, 0) as recovery_among_reruns,
    coalesce(a.rerun_attempts, 0) as rerun_attempts,
    coalesce(a.missing_listings, 0) as missing_listings,
    coalesce(a.empty_listings, 0) as empty_listings,
    coalesce(j.rerun_job_rows, 0) as rerun_job_rows,
    coalesce(j.both_timestamps, 0) as both_timestamps,
    coalesce(j.timed_job_rows, 0) as timed_job_rows,
    j.job_seconds,
    j.job_seconds_after_failure
from cases c
left join run_totals r using (case_name)
left join attempt_totals a using (case_name)
left join job_totals j using (case_name)
order by c.case_name
