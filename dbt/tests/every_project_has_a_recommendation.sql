{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Projects with a random failure but no recommendation. There is always a job to start with, so no row is expected.
select distinct repository
from {{ ref('rerun_random_failure_jobs') }}
where random_failures > 0 and repository not in (select repository from {{ ref('rerun_recommendations') }})
