-- Every number the report shows per project. Compare it with rerun-study.dax.
-- Costs cover the cost month, the last complete month of the data, in every project. A week belongs to the month of
-- its Thursday. Weeks and months are in UTC, whatever time zone DuckDB runs in.
with complete_months as (
    -- The month of the last week, or the month before it if the Thursday of the next week is in the same month.
    select date_trunc('month', window_end - interval 4 day)
        - case when month(window_end + interval 3 day) = month(window_end - interval 4 day) then interval 1 month else interval 0 month end
        as month
    from (select timezone('UTC', window_end) as window_end from analytics.rerun_workflow_kpis)
),

cost_period as (
    select r.run_id, r.recovered
    from analytics.rerun_run_outcomes as r
    where date_trunc('month', date_trunc('week', timezone('UTC', r.created_at)) + interval 3 day) = (select max(month) from complete_months)
),

starters as (
    select repository,
        sum(rerun_runs) filter (where started_by = 'person') as people,
        sum(rerun_runs) filter (where started_by = 'bot') as bots,
        sum(recovered_runs) filter (where started_by = 'person') as people_recovered,
        sum(recovered_runs) filter (where started_by = 'bot') as bots_recovered
    from analytics.rerun_recovery_by_starter
    group by repository
),

numbers as (
    select repository,
        sum(reruns) filter (where rerun_number = 2) as second_reruns,
        sum(successful_reruns) filter (where rerun_number = 1) / sum(reruns) filter (where rerun_number = 1) as first_success,
        sum(successful_reruns) filter (where rerun_number = 2) / sum(reruns) filter (where rerun_number = 2) as second_success
    from analytics.rerun_success_by_number
    group by repository
),

attempts as (
    select repository, count(*) as reruns, bool_and(has_job_listing) as all_jobs_read
    from analytics.reruns_after_failure
    semi join cost_period using (run_id)
    group by repository
),

costs as (
    select repository,
        sum(usd)::double as cost_usd,
        sum(job_execution_seconds) filter (where usd is not null) / 3600 as priced_hours,
        sum(job_execution_seconds) filter (where usd is null) / 3600 as own_machine_hours
    from analytics.rerun_job_costs
    semi join cost_period using (run_id)
    group by repository
),

random_failures as (
    select repository, sum(failures_run_again) as failures_run_again, sum(random_failures) as random_failures
    from analytics.rerun_random_failures
    where median_seconds >= 60
    group by repository
)

select
    k.repository,
    k.observed_runs as workflow_runs,
    count(*) as failed_runs,
    count(*) filter (where r.rerun_initial_failure) as rerun_runs,
    count(*) filter (where r.recovered) as recovered_runs,
    round(median(t.seconds_to_green) / 60, 3) as minutes_to_green,
    round(any_value(case when people >= 10 and bots >= 10 then people_recovered / people end), 6) as recovery_after_person,
    round(any_value(case when people >= 10 and bots >= 10 then bots_recovered / bots end), 6) as recovery_after_bot,
    round(any_value(case when second_reruns >= 25 and people > coalesce(bots, 0) then first_success end), 6) as first_rerun_success,
    round(any_value(case when second_reruns >= 25 and people > coalesce(bots, 0) then second_success end), 6) as second_rerun_success,
    any_value(a.reruns) as reruns,
    round(any_value(case when all_jobs_read then cost_usd end), 3) as cost_usd,
    round(any_value(case when all_jobs_read then cost_usd end) / nullif(count(*) filter (where p.recovered), 0), 3) as cost_per_green_run,
    round(any_value(case when all_jobs_read then priced_hours end), 3) as priced_hours,
    -- As the Own Machine Hours measure: a project with a cost and no hours on its own machines has 0, not empty.
    round(any_value(case when all_jobs_read and cost_usd is not null then coalesce(own_machine_hours, 0) end), 3) as own_machine_hours,
    any_value(f.failures_run_again) as job_failures_run_again,
    any_value(f.random_failures) as random_failures
from analytics.rerun_workflow_kpis as k
join analytics.rerun_run_outcomes as r using (repository, workflow_id)
left join analytics.rerun_recovery_times as t using (repository, workflow_id, run_id)
left join cost_period as p on p.run_id = r.run_id
left join starters using (repository)
left join numbers using (repository)
left join attempts as a using (repository)
left join costs using (repository)
left join random_failures as f using (repository)
where r.initially_failed
group by k.repository, k.observed_runs
order by k.repository;
