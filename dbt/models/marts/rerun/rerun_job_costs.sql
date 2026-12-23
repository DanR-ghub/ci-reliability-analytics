-- Job time in reruns of failed runs, at GitHub list prices from December 3, 2026.
-- https://docs.github.com/en/billing/reference/actions-runner-pricing
with prices(os, arm, cores, usd_per_minute) as (
    values
        ('linux', false, 1, 0.002), ('linux', false, 2, 0.006), ('linux', false, 4, 0.012),
        ('linux', false, 8, 0.022), ('linux', false, 16, 0.042), ('linux', false, 32, 0.082),
        ('linux', false, 64, 0.162), ('linux', true, 2, 0.005), ('linux', true, 16, 0.026),
        ('windows', false, 2, 0.010), ('windows', false, 8, 0.042), ('windows', false, 16, 0.082),
        ('windows', false, 32, 0.162), ('windows', false, 64, 0.322), ('windows', true, 2, 0.010),
        ('macos', false, 3, 0.062), ('macos', false, 5, 0.102)
),

machines as (
    select
        o.repository,
        o.workflow_id,
        o.run_id,
        o.run_attempt,
        o.job_id,
        o.job_execution_seconds,
        array_to_string(j.labels, ' ') as label,
        replace(regexp_extract(label, '(ubuntu|windows|macos)', 1), 'ubuntu', 'linux') as os,
        regexp_matches(label, '(^|-)arm(-|$)') as arm,
        case
            when regexp_matches(label, '-[0-9]+-?core') then regexp_extract(label, '([0-9]+)-?core', 1)::integer
            when label = 'ubuntu-slim' then 1
            when regexp_matches(label, '^(ubuntu|windows)-(latest|[0-9.]+)(-vs[0-9]+)?(-arm)?$') then 2
            when regexp_matches(label, '^macos-(latest|[0-9]+)(-intel)?$') then 3
            when regexp_matches(label, '^macos-(latest|[0-9]+)-xlarge$') then 5
        end as cores
    from {{ ref('rerun_job_outcomes') }} as o
    join {{ ref('stg_rerun__jobs') }} as j using (repository, workflow_id, run_id, run_attempt, job_id)
    where o.initially_failed and o.job_execution_seconds is not null
)

select
    m.* exclude (arm, cores, os),
    ceil(m.job_execution_seconds / 60.0)::integer as billed_minutes,
    p.usd_per_minute,
    ceil(m.job_execution_seconds / 60.0)::integer * p.usd_per_minute as usd
from machines as m
left join prices as p using (os, arm, cores)
