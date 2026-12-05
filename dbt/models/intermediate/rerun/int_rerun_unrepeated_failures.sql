-- Failed runs that nobody reran. A fixed random sample of 150 in each window of a project has its failed jobs read.
-- The sample is drawn in each window, so a new window never changes the sample of an earlier one,
-- whose failed jobs are already saved.
select
    repository,
    workflow_id,
    run_id,
    window_start,
    row_number() over (partition by repository, window_start order by md5(run_id::varchar)) <= 150 as sampled
from {{ ref('int_rerun_runs') }}
where initially_failed and not rerun_initial_failure
