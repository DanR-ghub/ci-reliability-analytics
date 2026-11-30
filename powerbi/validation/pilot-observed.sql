-- Independent SQL comparison for the observed pilot dashboard.
with observations as (
    select
        case when repository in ('microsoft/TypeScript', 'google/guava', 'docker/compose')
            then 'Portfolio' else 'Control' end as cohort,
        initially_failed,
        recovered
    from analytics.run_recovery
    where fixture <> 'synthetic.json'
),
counts as (
    select coalesce(cohort, 'Overall') as cohort, count(*) as runs,
        sum(initially_failed) as failed, sum(recovered) as recovered
    from observations
    group by grouping sets ((cohort), ())
),
inputs as (
    select *, recovered::double / nullif(failed, 0) as rate, 1.95996398454005 as z
    from counts
),
wilson as (
    select cohort, runs, failed, recovered, rate,
        (rate + z*z/(2*failed) - z*sqrt(rate*(1-rate)/failed + z*z/(4*failed*failed))) / (1+z*z/failed) as low,
        (rate + z*z/(2*failed) + z*sqrt(rate*(1-rate)/failed + z*z/(4*failed*failed))) / (1+z*z/failed) as high
    from inputs where failed > 0
)
select cohort, runs, failed, recovered, rate, low, high
from wilson
union all
select 'Portfolio - Control', null, null, null, p.rate - c.rate,
    p.rate - c.rate - sqrt(pow(p.rate-p.low, 2) + pow(c.high-c.rate, 2)),
    p.rate - c.rate + sqrt(pow(p.high-p.rate, 2) + pow(c.rate-c.low, 2))
from wilson p cross join wilson c
where p.cohort = 'Portfolio' and c.cohort = 'Control'
order by cohort;
