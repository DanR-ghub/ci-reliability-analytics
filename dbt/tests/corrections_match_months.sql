-- The runs that count as failed in report_corrections are the failed runs of report_months, month by month.
with corrections as (
    select repository, month, runs, rerun_runs, recovered_runs
    from {{ ref('report_corrections') }}
    where first_result = 'failure'
),

months as (
    select repository, month, failed_runs as runs, rerun_runs, recovered_runs
    from {{ ref('report_months') }}
    where failed_runs > 0
)

select coalesce(c.repository, m.repository) as repository, coalesce(c.month, m.month) as month
from corrections as c
full join months as m using (repository, month)
where c.repository is null
    or m.repository is null
    or (c.runs, c.rerun_runs, c.recovered_runs) is distinct from (m.runs, m.rerun_runs, m.recovered_runs)
