-- What each project should do. Every recommendation needs at least 25 cases behind it.
with random_jobs as (
    select
        *,
        random_failures / sum(random_failures) over (partition by repository) as share,
        row_number() over (partition by repository order by random_failures desc, job_name) as position
    from {{ ref('rerun_random_failures') }}
    where median_seconds >= 60
),

-- 95% Wilson intervals for the first and the second rerun.
success as (
    select
        *,
        successful_reruns / reruns as rate,
        (rate + 1.9208 / reruns) / (1 + 3.8416 / reruns) as center,
        1.96 * sqrt(rate * (1 - rate) / reruns + 0.9604 / reruns ** 2) / (1 + 3.8416 / reruns) as margin
    from {{ ref('rerun_success_by_number') }}
)

select
    repository,
    'Fix this job first: ' || job_name as recommendation,
    format('It ran again after {} failures and passed {} times on the same commit.', failures_run_again, random_failures) as reason
from random_jobs
where position = 1 and random_failures >= 25 and share >= 0.1

union all

select
    f.repository,
    'Check the failure before a second rerun',
    format('{} of {} second reruns succeeded, compared with {} of {} first ones.',
        s.successful_reruns, s.reruns, f.successful_reruns, f.reruns)
from success as f
join success as s using (repository)
where f.rerun_number = 1 and s.rerun_number = 2 and s.reruns >= 25
    and s.center + s.margin < f.center - f.margin

union all

select
    repository,
    'Rerun the failed jobs once, automatically',
    format('People typically wait {:.1f} hours to rerun. Removing the wait costs about ${:.2f} per run.',
        median_seconds_saved / 3600, (extra_usd / sooner_runs)::double)
from {{ ref('rerun_automatic_reruns') }}
where assumption = 'never pass' and sooner_runs >= 25
    and median_seconds_saved >= 3600 and extra_usd / sooner_runs <= 2

union all

select
    repository,
    'Limit the reruns that bots start',
    format('{} of {} runs turned green after a bot reran them.', recovered_runs, rerun_runs)
from {{ ref('rerun_recovery_by_starter') }}
where started_by = 'bot' and rerun_runs >= 25 and recovered_runs / rerun_runs < 0.1
