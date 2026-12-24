-- How certain the shares are that the reports and the recommendations use, as 95% intervals. Runs of the same week often
-- fail together, for example when a server is down, so they say less than independent runs. times_fewer_runs is how many
-- times fewer independent runs would be as certain, from how much the weeks differ. The interval is the Wilson interval
-- for that many fewer runs. The method is in docs/analysis/rerun-study-protocol.md.
with reruns as (
    select
        a.repository,
        a.run_id,
        a.rerun_number,
        a.previous_conclusion,
        a.by_bot,
        a.conclusion = 'success' as success,
        date_trunc('week', o.created_at) as week
    from {{ ref('reruns_after_failure') }} as a
    join {{ ref('rerun_run_outcomes') }} as o using (repository, workflow_id, run_id)
),

-- What failed in the first attempt, as in rerun_bot_reruns_by_failed_jobs.
failed as (
    select
        repository,
        run_id,
        bool_or(regexp_matches(name, '/ build')) as build,
        bool_or(regexp_matches(name, '/ test')) as test
    from {{ ref('stg_rerun__failed_jobs') }}
    group by repository, run_id
),

cases as (
    select repository, 'recovery' as share, date_trunc('week', created_at) as week, recovered as success
    from {{ ref('rerun_run_outcomes') }}
    where rerun_initial_failure
    union all
    select repository, 'first rerun', week, success from reruns where rerun_number = 1
    union all
    select repository, 'second rerun', week, success from reruns where rerun_number = 2 and previous_conclusion = 'failure'
    union all
    select repository, 'bot reruns', week, success from reruns where by_bot
    union all
    select r.repository, case when f.build then 'bot reruns of builds' else 'bot reruns of tests' end, r.week, r.success
    from reruns as r
    join failed as f using (repository, run_id)
    where r.by_bot and r.rerun_number = 1 and f.build <> f.test
),

weeks as (
    select repository, share, week, count(*) as runs, count(*) filter (where success) as successes
    from cases
    group by all
),

shares as (
    select
        repository,
        share,
        count(*) as weeks,
        sum(runs)::bigint as runs,
        sum(successes)::bigint as successes,
        sum(successes) / sum(runs) as rate
    from weeks
    group by all
),

-- How far the weeks are from the average share of the project.
spread as (
    select w.repository, w.share, sum((w.successes - s.rate * w.runs) ** 2) as squares
    from weeks as w
    join shares as s using (repository, share)
    group by all
),

certainty as (
    select
        s.*,
        -- Never under 1. One week, or a share of 0% or 100%, cannot show how much the weeks differ.
        round(greatest(coalesce(
            s.weeks / nullif(s.weeks - 1, 0) * d.squares / nullif(s.runs * s.rate * (1 - s.rate), 0), 1), 1), 4)
            as times_fewer_runs
    from shares as s
    join spread as d using (repository, share)
),

margins as (
    select
        *,
        1.959963984540054 ** 2 * times_fewer_runs / runs as z,
        (rate + z / 2) / (1 + z) as center,
        sqrt(z * rate * (1 - rate) + z ** 2 / 4) / (1 + z) as margin
    from certainty
)

select repository, share, weeks, runs, successes, rate, times_fewer_runs, center - margin as low, center + margin as high
from margins
