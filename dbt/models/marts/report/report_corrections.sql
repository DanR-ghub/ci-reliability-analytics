-- One row per project, month, and first result of the runs that GitHub reports as failed: failure for the runs that
-- count as failed, never_started for the runs in which no job started, and stopped_by_gate for the runs in which only
-- a job that stops CI on purpose failed. The study leaves out the last two, and this table shows what that changes.
-- The month is the month of the Thursday of the week of the run, as in report_months.
select
    o.repository,
    date_trunc('month', date_trunc('week', o.created_at) + interval 3 day)::date as month,
    o.first_conclusion as first_result,
    count(*) as runs,
    count(*) filter (where o.has_rerun) as rerun_runs,
    count(*) filter (where o.has_later_success) as recovered_runs
from {{ ref('rerun_run_outcomes') }} as o
where o.eligibility = 'eligible'
    and o.first_conclusion in ('failure', 'never_started', 'stopped_by_gate')
    and o.repository in (select repository from {{ ref('projects') }})
group by all
