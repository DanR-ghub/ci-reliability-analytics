-- Compare these results with the DAX query for the same snapshot.
with slices as (
    select 'All fixtures' as slice, initially_failed, recovered
    from analytics.run_recovery
    union all
    select 'Portfolio', initially_failed, recovered
    from analytics.run_recovery
    where repository in ('microsoft/TypeScript', 'google/guava', 'docker/compose')
    union all
    select 'TypeScript workflow 73', initially_failed, recovered
    from analytics.run_recovery
    where repository = 'microsoft/TypeScript' and workflow_id = 73
    union all
    select '2026-11-26 UTC', initially_failed, recovered
    from analytics.run_recovery
    where run_created_at >= '2026-11-26 00:00:00+00'
      and run_created_at < '2026-11-27 00:00:00+00'
    union all
    select 'Zero initial failures', initially_failed, recovered
    from analytics.run_recovery
    where fixture = 'synthetic.json' and run_id = 3
)
select
    slice,
    count(*) as runs,
    sum(initially_failed) as initially_failed_runs,
    sum(recovered) as recovered_runs,
    cast(sum(recovered) as double) / nullif(sum(initially_failed), 0) as recovery_rate
from slices
group by slice
order by slice;
