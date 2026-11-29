with totals as (
    select
        fixture,
        source_kind,
        repository,
        workflow_id,
        count(*) as runs,
        sum(initially_failed) as initially_failed_runs,
        sum(recovered) as recovered_runs
    from {{ ref('run_recovery') }}
    group by fixture, source_kind, repository, workflow_id
)

select
    *,
    cast(recovered_runs as double) / nullif(initially_failed_runs, 0) as recovery_rate
from totals
