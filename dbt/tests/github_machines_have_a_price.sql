{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis'], severity='warn') }}

-- A machine whose label starts with the name of a GitHub image but has no price. A new image would otherwise count as
-- one of the project's own machines. It only warns, so a new label does not stop the weekly refresh.
select repository, label, count(*) as jobs
from {{ ref('rerun_job_costs') }}
where usd_per_minute is null and regexp_matches(label, '^(ubuntu|windows|macos)-[^ ]+$')
group by all
