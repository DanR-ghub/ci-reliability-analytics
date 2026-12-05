-- All runs of each project by day, for the number of workflow runs in the browser report.
select repository, created_at::date as day, count(*) as runs
from {{ ref('rerun_run_outcomes') }}
group by all
