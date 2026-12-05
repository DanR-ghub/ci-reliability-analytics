-- Every job that started in a rerun of a failed run, with its machine and cost.
select
    o.run_id || '/' || o.run_attempt as rerun_key,
    o.repository,
    o.job_id,
    j.name as job,
    case when c.usd is not null then c.label when c.job_id is not null then 'Own machine' end as machine,
    {{ readable('o.conclusion') }} as result,
    o.job_execution_seconds as seconds,
    c.usd
from {{ ref('rerun_job_outcomes') }} as o
join {{ ref('stg_rerun__jobs') }} as j using (repository, workflow_id, run_id, run_attempt, job_id)
left join {{ ref('rerun_job_costs') }} as c using (repository, workflow_id, run_id, run_attempt, job_id)
where o.initially_failed and o.start_attribution = 'started_in_attempt' and o.conclusion <> 'skipped'
