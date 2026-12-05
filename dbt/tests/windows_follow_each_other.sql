{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Each window of a workflow starts where the one before it ended. An overlap would count runs twice,
-- and a gap would leave runs out without anyone noticing.
with windows as (
    select
        repository,
        workflow_id,
        window_start,
        window_end,
        lag(window_end) over (partition by repository, workflow_id order by window_start) as previous_end
    from {{ source('rerun_input', 'cohorts') }}
)

select *
from windows
where window_end <= window_start or window_start is distinct from coalesce(previous_end, window_start)
