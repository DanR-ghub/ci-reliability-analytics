{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Every job in the seed ci_gates is the name of a job that failed in its project, so that a typo cannot leave its
-- runs in the results. Projects without failed jobs in the data, as in the test fixtures, are not checked.
select g.repository, g.job
from {{ ref('ci_gates') }} as g
left join {{ ref('stg_rerun__failed_jobs') }} as f on f.repository = g.repository and f.name = g.job
where f.run_id is null
    and g.repository in (select repository from {{ ref('stg_rerun__failed_jobs') }})
