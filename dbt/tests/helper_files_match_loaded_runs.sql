{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Every row of the helper files must belong to a loaded run. Projects that were not loaded are skipped,
-- because the tests build only some of the projects.
with loaded as (
    select distinct repository from {{ ref('stg_rerun__runs') }}
),

helper_runs as (
    select 'recovery_times' as file, repository, run_id from {{ ref('stg_rerun__recovery_times') }}
    union all
    select 'failed_jobs', repository, run_id from {{ ref('stg_rerun__failed_jobs') }}
    union all
    select 'failure_causes', repository, run_id from {{ ref('stg_rerun__failure_causes') }}
    union all
    select 'unstarted_runs', repository, run_id from {{ ref('stg_rerun__unstarted_runs') }}
)

select s.*
from helper_runs as s
semi join loaded using (repository)
anti join {{ ref('stg_rerun__runs') }} as r using (repository, run_id)
