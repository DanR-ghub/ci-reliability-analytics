-- One row per workflow, with the whole period that its windows cover together.
select
    repository,
    workflow_id,
    min(window_start) as window_start,
    max(window_end) as window_end,
    max(attempt_start_cutoff) as attempt_start_cutoff,
    count(*) as windows
from {{ ref('stg_rerun__cohorts') }}
group by repository, workflow_id
