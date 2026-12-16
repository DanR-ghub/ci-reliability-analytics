-- What each project should do, in the order to do it. Every recommendation needs at least 25 cases behind it.
with fix_jobs as (
    select
        *,
        row_number() over (partition by repository order by random_failures desc, job_group) as position,
        count(*) over (partition by repository) as jobs,
        job_group || case when shards > 1 then ' (all shards)' else '' end as job_label
    from {{ ref('rerun_fix_job_candidates') }}
    where still_failing
),

-- Random failures of the last four weeks in projects with no job to fix. They are spread over many jobs.
spread as (
    select
        repository,
        sum(recent_random_failures) as recent_random_failures,
        count(*) filter (where recent_random_failures > 0) as jobs
    from {{ ref('rerun_random_failure_jobs') }}
    where repository not in (select repository from fix_jobs)
    group by repository
),

-- The cause of at least half of their random failures of the last four weeks that have a log, if it has 25 cases.
main_causes as (
    select
        repository,
        cause,
        count(*) as failures,
        sum(count(*)) over (partition by repository) as with_log
    from {{ ref('rerun_random_failure_causes') }}
    where recent and cause <> 'no log'
    group by repository, cause
    qualify failures >= 25 and failures >= 0.5 * with_log
),

-- 95% Wilson intervals for the first and the second rerun.
success as (
    select
        *,
        successful_reruns / reruns as rate,
        (rate + 1.9208 / reruns) / (1 + 3.8416 / reruns) as center,
        1.96 * sqrt(rate * (1 - rate) / reruns + 0.9604 / reruns ** 2) / (1 + 3.8416 / reruns) as margin
    from {{ ref('rerun_success_by_number') }}
),

-- Reruns that bots started, with a 95% Wilson interval for their success and the job hours of those that failed.
bot_reruns as (
    select
        r.repository,
        count(distinct r.run_id || '|' || r.run_attempt) as reruns,
        count(distinct r.run_id || '|' || r.run_attempt) filter (where r.conclusion <> 'success') as failed_reruns,
        sum(j.job_execution_seconds) filter (where r.conclusion <> 'success') / 3600 as failed_hours
    from {{ ref('reruns_after_failure') }} as r
    left join {{ ref('rerun_job_outcomes') }} as j
        on j.repository = r.repository and j.run_id = r.run_id and j.run_attempt = r.run_attempt
        and j.start_attribution = 'started_in_attempt'
    where r.by_bot
    group by r.repository
),

bot_success as (
    select
        *,
        1 - failed_reruns / reruns as rate,
        (rate + 1.9208 / reruns) / (1 + 3.8416 / reruns) as center,
        1.96 * sqrt(rate * (1 - rate) / reruns + 0.9604 / reruns ** 2) / (1 + 3.8416 / reruns) as margin
    from bot_reruns
)

-- One or two jobs get a recommendation each. With three or more, the random failures are spread over many tests, so
-- the jobs share one recommendation.
select
    repository,
    position as priority,
    case when position = 1 then 'Fix this job first: ' else 'Then fix this job: ' end || job_label as recommendation,
    format('It ran again after {:,} failures and passed {:,} times on the same commit, the last time on {}.',
        failures_run_again, random_failures, strftime(timezone('UTC', last_random_failure), '%B %-d')) as reason
from fix_jobs
where jobs <= 2

union all

select
    repository,
    1,
    'Fix these jobs first: ' || string_agg(job_group, '; ' order by position),
    format('Together, their shards ran again after {:,} failures and passed {:,} times on the same commit.',
        sum(failures_run_again), sum(random_failures))
from fix_jobs
where jobs >= 3
group by repository

union all

-- No job fails at random often enough to fix it first, so the advice follows the main cause of the random failures.
-- Without one, the tests that fail at random have to be found across jobs. Only Airflow loses machines this often, and
-- its logs name AWS Spot machines, so the advice names them too.
select
    s.repository,
    5,
    case
        when c.cause = 'machine' then 'Move long jobs off Spot machines'
        when c.cause = 'download' then 'Make downloads more reliable'
        when c.cause = 'test' and t.test is not null then 'Fix this test first: ' || t.test
        else 'Find the tests that fail at random'
    end,
    case
        when c.cause = 'machine' then format(
            'In the last four weeks, the machine was lost in {:,} of {:,} random failures.', c.failures, c.with_log)
        when c.cause = 'download' then format(
            'In the last four weeks, {:,} of {:,} random failures came from a download or another server, not from a '
            || 'test.', c.failures, c.with_log)
        when c.cause = 'test' and t.test is not null then format(
            'In the last four weeks, it failed in {:,} runs of {:,} pull requests.', t.failed_runs, t.pull_requests)
        else format(
            'In the last four weeks, {:,} jobs failed at random {:,} times.', s.jobs, s.recent_random_failures)
    end
from spread as s
left join main_causes as c using (repository)
left join {{ ref('rerun_random_failure_tests') }} as t on t.repository = s.repository and t.rank = 1
where s.recent_random_failures >= 25

union all

select
    repository,
    10,
    'Rerun the failed jobs once, automatically',
    format('People typically wait {:.1f} hours to rerun. Removing the wait costs about ${:.2f} per run.',
        median_seconds_saved / 3600, (extra_usd / sooner_runs)::double)
from {{ ref('rerun_automatic_reruns') }}
where assumption = 'never pass' and sooner_runs >= 25
    and median_seconds_saved >= 3600 and extra_usd / sooner_runs <= 2

union all

select
    f.repository,
    20,
    'Check the failure before a second rerun',
    format('{:,} of {:,} second reruns succeeded, compared with {:,} of {:,} first ones.',
        s.successful_reruns, s.reruns, f.successful_reruns, f.reruns)
from success as f
join success as s using (repository)
where f.rerun_number = 1 and s.rerun_number = 2 and s.reruns >= 25
    and s.center + s.margin < f.center - f.margin

union all

-- Bots rerun every failure. If most of their reruns fail again, they rerun failures that are not random.
select
    repository,
    30,
    'Limit the reruns that bots start',
    format('{:,} of {:,} reruns that a bot started failed again, and took {:,} job hours.',
        failed_reruns, reruns, round(failed_hours)::bigint)
from bot_success
where reruns >= 25 and center + margin < 0.5
