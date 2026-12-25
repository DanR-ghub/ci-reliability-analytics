-- What each project should do, in the order to do it. Every rule needs at least 25 cases, except for a test to fix.
-- A project that no rule fits still gets a place to start: the job with the most random failures lately.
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

-- The test that failed in the most runs of the last four weeks, if it still fails.
frequent_tests as (
    select *
    from {{ ref('rerun_random_failure_tests') }}
    where still_failing
    qualify row_number() over (partition by repository order by rank) = 1
),

-- The test to fix when tests are the main cause, but no test above still fails. It failed in at least 5 runs of all the
-- logs, in at least 3 pull requests of the last four weeks, and at least once in the last week, and its project has not
-- fixed it since.
lasting_tests as (
    select
        repository,
        test,
        count(distinct run_id) as failed_runs,
        count(distinct pull_request) as pull_requests,
        max(created_at) as last_failure
    from (select *, unnest(tests) as test from {{ ref('rerun_random_failure_causes') }})
    join {{ ref('int_rerun_periods') }} as p using (repository)
    where (repository, test) not in (select (repository, test) from {{ ref('rerun_fixed_tests') }})
    group by repository, test
    having count(distinct run_id) >= 5 and count(distinct pull_request) filter (where recent) >= 3
        and max(created_at) >= any_value(p.window_end) - interval 7 day
    qualify row_number() over (
        partition by repository
        order by count(distinct run_id) filter (where recent) desc, count(distinct run_id) desc, max(created_at) desc, test
    ) = 1
),

first_logs as (
    select repository, min(created_at) as first_log
    from {{ ref('rerun_random_failure_causes') }}
    where cause <> 'no log'
    group by repository
),

-- The success of the first and the second rerun, with intervals that count with runs of a week that fail together.
success as (
    select
        f.repository,
        f.successes as successful_first_reruns,
        f.runs as first_reruns,
        s.successes as successful_second_reruns,
        s.runs as second_reruns
    from {{ ref('rerun_rate_intervals') }} as f
    join {{ ref('rerun_rate_intervals') }} as s using (repository)
    where f.share = 'first rerun' and s.share = 'second rerun' and s.runs >= 25 and s.high < f.low
),

-- Projects where most reruns that bots start fail again, with the job hours of the reruns that failed.
bot_reruns as (
    select
        i.repository,
        i.runs as reruns,
        i.runs - i.successes as failed_reruns,
        (
            select sum(j.job_execution_seconds) / 3600
            from {{ ref('reruns_after_failure') }} as r
            join {{ ref('rerun_job_outcomes') }} as j
                on j.repository = r.repository and j.run_id = r.run_id and j.run_attempt = r.run_attempt
                and j.start_attribution = 'started_in_attempt'
            where r.by_bot and r.conclusion <> 'success' and r.repository = i.repository
        ) as failed_hours
    from {{ ref('rerun_rate_intervals') }} as i
    where i.share = 'bot reruns' and i.runs >= 25 and i.high < 0.5
),

builds_fail_again as (
    select
        b.repository,
        b.runs as reruns,
        b.successes as successful_reruns,
        k.failed_hours,
        t.runs as test_reruns,
        t.successes as successful_test_reruns
    from {{ ref('rerun_rate_intervals') }} as b
    join {{ ref('rerun_rate_intervals') }} as t using (repository)
    join {{ ref('rerun_bot_reruns_by_failed_jobs') }} as k on k.repository = b.repository and k.failed_jobs = 'builds'
    where b.share = 'bot reruns of builds' and t.share = 'bot reruns of tests' and b.runs >= 25 and t.runs >= 25
        and b.high < t.low
),

rules as (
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
-- Only Airflow loses machines this often, and its logs name AWS Spot machines, so the advice names them too. The
-- numbers cover the last four weeks, except for a test that needed all the logs to be named.
select
    s.repository,
    5,
    case
        when c.cause = 'machine' then 'Move long jobs off Spot machines'
        when c.cause = 'download' then 'Make downloads more reliable'
        else 'Fix this test first: ' || coalesce(t.test, l.test)
    end,
    case
        when c.cause = 'machine' then format(
            'The machine was lost in {:,} of {:,} random failures.', c.failures, c.with_log)
        when c.cause = 'download' then format(
            '{:,} of {:,} random failures came from a download or another server, not from a test.',
            c.failures, c.with_log)
        when t.test is not null then format(
            'It failed in {:,} runs of {:,} pull requests in the four weeks to {}, the last time on {}.', t.failed_runs,
            t.pull_requests, strftime(timezone('UTC', p.window_end) - interval 1 day, '%B %-d'),
            strftime(timezone('UTC', t.last_failure), '%B %-d'))
        else format(
            'It failed in {:,} runs of {:,} pull requests since {}, the last time on {}.', l.failed_runs, l.pull_requests,
            strftime(timezone('UTC', g.first_log), '%B %-d'), strftime(timezone('UTC', l.last_failure), '%B %-d'))
    end
from spread as s
join main_causes as c using (repository)
join first_logs as g using (repository)
join {{ ref('int_rerun_periods') }} as p using (repository)
left join frequent_tests as t on t.repository = s.repository
left join lasting_tests as l on l.repository = s.repository
where s.recent_random_failures >= 25
    and (c.cause in ('machine', 'download') or (c.cause = 'test' and coalesce(t.test, l.test) is not null))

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
    repository,
    20,
    'Check the failure before a second rerun',
    format('{:,} of {:,} second reruns succeeded, compared with {:,} of {:,} first ones.',
        successful_second_reruns, second_reruns, successful_first_reruns, first_reruns)
from success

union all

-- Bots rerun every failure. If most of their reruns fail again, they rerun failures that are not random. If a rerun helps
-- after a failed test much more often than after a failed build, the advice says which ones to stop.
select
    s.repository,
    30,
    case when k.repository is null then 'Limit the reruns that bots start' else 'Let bots rerun tests, but not builds' end,
    case
        when k.repository is null then format(
            '{:,} of {:,} reruns that a bot started failed again, and took {:,} job hours.',
            s.failed_reruns, s.reruns, round(s.failed_hours)::bigint)
        else format(
            '{:,} of {:,} bot reruns succeeded after a failed test, but only {:,} of {:,} after a failed build. '
            || 'The build reruns that failed again took {:,} job hours.',
            k.successful_test_reruns, k.test_reruns, k.successful_reruns, k.reruns, round(k.failed_hours)::bigint)
    end
from bot_reruns as s
left join builds_fail_again as k using (repository)
),

-- Where to start when the random failures are spread over many jobs and the logs give no advice, or when no rule fits
-- the project at all: the job with the most random failures in its last four weeks, or before them if it had none.
-- Failures of tests that have stopped failing since do not count for the choice, but the sentence gives all of them.
start_jobs as (
    select
        j.*,
        p.window_end,
        sum(j.recent_random_failures) over (partition by j.repository) as recent_in_project,
        sum(j.random_failures) over (partition by j.repository) as in_project
    from {{ ref('rerun_random_failure_jobs') }} as j
    join {{ ref('int_rerun_periods') }} as p using (repository)
    where j.random_failures > 0
    qualify row_number() over (
        partition by j.repository
        order by j.recent_without_stopped_tests desc, j.recent_random_failures desc, j.random_failures desc, j.job_group
    ) = 1
)

select * from rules

union all

select
    repository,
    40,
    'Start with this job: ' || job_group || case when shards > 1 then ' (all shards)' else '' end,
    case
        when recent_random_failures > 0 then format(
            'It had {:,} of the {:,} random failures in the four weeks to {}.', recent_random_failures,
            recent_in_project, strftime(timezone('UTC', window_end) - interval 1 day, '%B %-d'))
        else format(
            'It had {:,} of the {:,} random failures, the last one on {}.', random_failures, in_project,
            strftime(timezone('UTC', last_random_failure), '%B %-d'))
    end
from start_jobs
where repository not in (select repository from rules where priority <= 5)
    and (recent_in_project >= 25 or repository not in (select repository from rules))
