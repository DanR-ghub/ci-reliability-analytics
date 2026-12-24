{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Shares whose runs differ from the models that the reports show, or whose interval does not hold the share.
with expected as (
    select repository, 'recovery' as share, sum(rerun_initial_failure::int) as runs, sum(recovered::int) as successes
    from {{ ref('rerun_run_outcomes') }}
    group by repository
    having runs > 0

    union all
    select repository, if(rerun_number = 1, 'first rerun', 'second rerun'), sum(reruns), sum(successful_reruns)
    from {{ ref('rerun_success_by_number') }}
    where rerun_number <= 2
    group by all

    union all
    select repository, 'bot reruns', count(*), count(*) filter (where conclusion = 'success')
    from {{ ref('reruns_after_failure') }}
    where by_bot
    group by repository

    union all
    select repository, 'bot reruns of ' || failed_jobs, reruns, successful_reruns
    from {{ ref('rerun_bot_reruns_by_failed_jobs') }}
    where failed_jobs in ('builds', 'tests')
)

select repository, share, i.runs, i.successes, i.low, i.high, e.runs as expected_runs, e.successes as expected_successes
from {{ ref('rerun_rate_intervals') }} as i
full join expected as e using (repository, share)
where i.runs is distinct from e.runs or i.successes is distinct from e.successes
    or not (i.times_fewer_runs >= 1 and i.low >= -1e-9 and i.high <= 1 + 1e-9
        and i.low <= i.rate + 1e-9 and i.rate <= i.high + 1e-9)
