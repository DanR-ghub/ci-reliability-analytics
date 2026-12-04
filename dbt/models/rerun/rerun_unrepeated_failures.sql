-- Failed runs that nobody reran. A fixed random sample of 150 per project has its failed jobs read.
select
    repository,
    workflow_id,
    run_id,
    row_number() over (partition by repository order by md5(run_id::varchar)) <= 150 as sampled
from {{ ref('rerun_run_outcomes') }}
where initially_failed and not rerun_initial_failure
