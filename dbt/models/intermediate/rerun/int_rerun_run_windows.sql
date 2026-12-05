-- Each run with the window it was collected in. A workflow has one window per collection, and the windows
-- of a workflow do not overlap, so every run belongs to exactly one of them.
select
    r.repository,
    r.workflow_id,
    r.run_id,
    c.window_start,
    c.window_end,
    c.attempt_start_cutoff
from {{ ref('stg_rerun__runs') }} as r
join {{ ref('stg_rerun__cohorts') }} as c
    on c.repository = r.repository
    and c.workflow_id = r.workflow_id
    and r.created_at >= c.window_start
    and r.created_at < c.window_end
