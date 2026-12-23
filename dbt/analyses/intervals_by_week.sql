{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- How much wider the 95% intervals are when runs of the same week can fail together. The Wilson interval of the reports
-- treats each run as independent. Here the weeks are the independent units: the standard error of a share comes from
-- how much each week differs from the average (a ratio estimator with weeks as clusters). It covers the recovery and
-- the shares that the recommendations compare. The protocol gives the numbers for the data up to December 13, 2026.
with reruns as (
    select
        a.repository,
        a.run_id,
        a.rerun_number,
        a.previous_conclusion,
        a.by_bot,
        a.conclusion = 'success' as success,
        date_trunc('week', timezone('UTC', o.created_at)) as week
    from {{ ref('reruns_after_failure') }} as a
    join {{ ref('rerun_run_outcomes') }} as o using (repository, workflow_id, run_id)
),

kinds as (
    select
        repository,
        run_id,
        bool_or(regexp_matches(name, '/ build')) as build,
        bool_or(regexp_matches(name, '/ test')) as test
    from {{ ref('stg_rerun__failed_jobs') }}
    group by repository, run_id
),

cases as (
    select repository, 'recovery' as share, date_trunc('week', timezone('UTC', created_at)) as week, recovered as success
    from {{ ref('rerun_run_outcomes') }}
    where rerun_initial_failure
    union all
    select repository, 'first rerun', week, success from reruns where rerun_number = 1
    union all
    select repository, 'second rerun', week, success from reruns where rerun_number = 2 and previous_conclusion = 'failure'
    union all
    select repository, 'reruns by bots', week, success from reruns where by_bot
    union all
    select repository, case when build then 'first bot rerun, builds' else 'first bot rerun, tests' end, week, success
    from reruns
    join kinds using (repository, run_id)
    where by_bot and rerun_number = 1 and build <> test
),

weekly as (
    select repository, share, week, count(*) as cases, count(*) filter (where success) as successes
    from cases
    group by all
),

totals as (
    select repository, share, count(*) as weeks, sum(cases) as cases, sum(successes) as successes, sum(successes) / sum(cases) as rate
    from weekly
    group by all
    having sum(cases) >= 25
),

spread as (
    select t.repository, t.share, sum((w.successes - t.rate * w.cases) ** 2) as squares
    from totals as t
    join weekly as w using (repository, share)
    group by all
),

margins as (
    select
        *,
        (rate + 1.9208 / cases) / (1 + 3.8416 / cases) as center,
        1.96 * sqrt(rate * (1 - rate) / cases + 0.9604 / cases ** 2) / (1 + 3.8416 / cases) as wilson_margin,
        1.96 * sqrt(weeks / (weeks - 1) * squares) / cases as week_margin
    from totals
    join spread using (repository, share)
)

select
    repository,
    share,
    successes::integer as successes,
    cases::integer as cases,
    round(100 * rate, 1) as rate,
    round(100 * (center - wilson_margin), 1) as wilson_low,
    round(100 * (center + wilson_margin), 1) as wilson_high,
    round(100 * (rate - week_margin), 1) as week_low,
    round(100 * (rate + week_margin), 1) as week_high,
    round(week_margin / wilson_margin, 2) as times_wider
from margins
order by share, repository
