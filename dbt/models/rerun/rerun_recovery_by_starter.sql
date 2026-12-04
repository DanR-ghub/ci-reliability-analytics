-- Failed runs that were rerun, grouped by who started the first rerun.
select
    repository,
    workflow_id,
    case first_rerun_by_bot when true then 'bot' when false then 'person' else 'unknown' end as started_by,
    count(distinct run_id) as rerun_runs,
    count(distinct run_id) filter (where conclusion = 'success') as recovered_runs
from {{ ref('reruns_after_failure') }}
group by all
