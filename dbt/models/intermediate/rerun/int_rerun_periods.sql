-- One row per workflow, with the whole period that its windows cover together.
select
    repository,
    workflow_id,
    min(window_start) as window_start,
    max(window_end) as window_end,
    max(attempt_start_cutoff) as attempt_start_cutoff,
    count(*) as windows,
    -- The last month that the data covers completely, the period of the costs. A week belongs to the month of its
    -- Monday, and a window ends on a Monday, so the month before the end is always complete.
    (date_trunc('month', max(window_end)) - interval 1 month)::date as cost_month
from {{ ref('stg_rerun__cohorts') }}
group by repository, workflow_id
