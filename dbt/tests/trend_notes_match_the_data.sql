{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

-- Trend notes that no longer match the data. I write the notes by hand, so this test calculates each number again and
-- builds the words that the note must contain. A note without a check also fails, so a new note needs one too.
with months as (
    select
        *,
        round(100 * rerun_runs / nullif(failed_runs, 0))::int as rerun_rate,
        round(100 * recovered_runs / nullif(rerun_runs, 0))::int as recovery,
        usd / nullif(recovered_runs, 0) as usd_per_green
    from {{ ref('report_months') }}
),

-- The same months as columns, because each note compares some of them.
by_month as (
    select
        repository,
        {% for number, name in [(3, 'mar'), (6, 'jun'), (7, 'jul'), (8, 'aug'), (9, 'sep'), (10, 'oct'), (11, 'nov')] %}
        max(rerun_rate) filter (where month(month) = {{ number }}) as {{ name }}_rate,
        max(recovery) filter (where month(month) = {{ number }}) as {{ name }}_recovery,
        max(usd_per_green) filter (where month(month) = {{ number }}) as {{ name }}_usd_per_green{{ ',' if not loop.last }}
        {% endfor %}
    from months
    where year(month) = 2026
    group by repository
),

runs as (
    select
        *,
        timezone('UTC', created_at)::date as day,
        date_trunc('month', date_trunc('week', timezone('UTC', created_at)) + interval 3 day)::date as month
    from {{ ref('rerun_run_outcomes') }}
),

-- The rerun rates of Angular in its first two weeks, and of VS Code around October 19.
weeks as (
    select
        repository,
        round(100 * count(*) filter (where rerun_initial_failure and day between '2026-02-09' and '2026-02-22')
            / nullif(count(*) filter (where initially_failed and day between '2026-02-09' and '2026-02-22'), 0))::int
            as first_two_weeks,
        round(100 * count(*) filter (where rerun_initial_failure and day between '2026-09-28' and '2026-10-18')
            / nullif(count(*) filter (where initially_failed and day between '2026-09-28' and '2026-10-18'), 0))::int
            as three_weeks_before,
        round(100 * count(*) filter (where rerun_initial_failure and day between '2026-10-19' and '2026-11-22')
            / nullif(count(*) filter (where initially_failed and day between '2026-10-19' and '2026-11-22'), 0))::int
            as five_weeks_after
    from runs
    group by repository
),

-- Rerun failures of PyTorch, by the jobs that failed first.
pytorch_jobs as (
    select
        run_id,
        bool_or(name like '%aarch64%' or name like 'linux-docs%') as aarch64_or_docs,
        bool_or(name like '%cuda13%clang20%') as cuda
    from {{ ref('stg_rerun__failed_jobs') }}
    where repository = 'pytorch/pytorch'
    group by run_id
),

pytorch as (
    select
        count(*) filter (where month(r.month) = 6) as june,
        count(*) filter (where month(r.month) = 6 and j.aarch64_or_docs) as june_jobs,
        count(*) filter (where month(r.month) = 6 and j.aarch64_or_docs and r.recovered) as june_jobs_green,
        count(*) filter (where month(r.month) = 6 and r.recovered) as june_green,
        count(*) filter (where month(r.month) = 7 and j.aarch64_or_docs is not true) as july_others,
        count(*) filter (where month(r.month) = 7 and j.aarch64_or_docs is not true and r.recovered) as july_others_green,
        count(*) filter (where month(r.month) = 8) as august,
        count(*) filter (where month(r.month) = 8 and j.cuda) as august_cuda,
        count(*) filter (where month(r.month) = 8 and j.cuda and r.recovered) as august_cuda_green,
        count(*) filter (where r.day between '2026-08-24' and '2026-08-30' and j.cuda) as cuda_week,
        count(*) filter (where month(r.month) = 9) as september,
        count(*) filter (where month(r.month) = 9 and j.cuda) as september_cuda
    from runs as r
    left join pytorch_jobs as j using (run_id)
    where r.repository = 'pytorch/pytorch' and r.rerun_initial_failure
),

-- Failed runs of Airflow that a bot reran, in the four weeks before and after October 26.
airflow_bots as (
    select
        count(distinct a.run_id) filter (where r.day between '2026-09-28' and '2026-10-25') as before,
        count(distinct a.run_id) filter (where r.day between '2026-10-26' and '2026-11-22') as after
    from {{ ref('reruns_after_failure') }} as a
    join runs as r using (repository, run_id)
    where a.repository = 'apache/airflow' and a.by_bot
),

expected(repository, day, words) as (
    select m.repository, date '2026-02-23',
        format('fell from {}% in the first two weeks to {}% in March', w.first_two_weeks, m.mar_rate)
    from by_month as m join weeks as w using (repository) where m.repository = 'angular/angular'

    union all
    select 'apache/airflow', date '2026-10-25',
        case when after > 2 * before then 'so bots rerun more failed runs from then on' else 'bots do not rerun more' end
    from airflow_bots

    union all
    select repository, date '2026-10-16',
        format('fell from {}% in the three weeks before October 19 to {}% in the five weeks after',
            three_weeks_before, five_weeks_after)
    from weeks where repository = 'microsoft/vscode'

    union all
    select repository, date '2026-11-06',
        case when nov_usd_per_green < oct_usd_per_green then 'the cost per run turned green fell in November'
            else 'the cost did not fall' end
    from by_month where repository = 'microsoft/vscode'

    union all
    select repository, date '2026-09-18',
        format('fell from {}% in September to {}% in October, and rose to {}% in November', sep_rate, oct_rate, nov_rate)
    from by_month where repository = 'netty/netty'

    union all
    select repository, date '2026-06-16',
        format('Recovery rose from {}% in June to {}% in July', jun_recovery, jul_recovery)
    from by_month where repository = 'pytorch/pytorch'

    union all
    select 'pytorch/pytorch', date '2026-06-16', format(
        'In June, {} of the {} rerun failures had failed in the aarch64 jobs or the docs build, and {} of them turned '
        || 'green. Of the other {}, {} did, about the same share as the other failures in July, {} of {}.',
        june_jobs, june, june_jobs_green, june - june_jobs, june_green - june_jobs_green, july_others_green, july_others)
    from pytorch

    union all
    select repository, date '2026-08-25',
        format('Recovery rose from {}% in August to {}% in September', aug_recovery, sep_recovery)
    from by_month where repository = 'pytorch/pytorch'

    union all
    select 'pytorch/pytorch', date '2026-08-25', format(
        'In August, {} of the {} rerun failures had failed in the CUDA 13 builds with clang20, and {} of them turned '
        || 'green. In September, {} of {} had.', august_cuda, august, august_cuda_green, september_cuda, september)
    from pytorch

    union all
    select 'pytorch/pytorch', date '2026-08-25',
        case when cuda_week > 0.5 * august_cuda then 'Most came in the week of August 24'
            else 'Most did not come in one week' end
    from pytorch
),

-- The changes from one month to the next that the notes describe, with the measure that changed.
month_changes(repository, day, family, first, second) as (
    values
        ('angular/angular', date '2026-02-23', 'rerun-rate-months', date '2026-02-01', date '2026-03-01'),
        ('microsoft/vscode', date '2026-10-16', 'rerun-rate-months', date '2026-10-01', date '2026-11-01'),
        ('netty/netty', date '2026-09-18', 'rerun-rate-months', date '2026-09-01', date '2026-10-01'),
        ('netty/netty', date '2026-09-18', 'rerun-rate-months', date '2026-10-01', date '2026-11-01'),
        ('pytorch/pytorch', date '2026-06-16', 'recovery-months', date '2026-06-01', date '2026-07-01'),
        ('pytorch/pytorch', date '2026-08-25', 'recovery-months', date '2026-08-01', date '2026-09-01')
),

-- A note must name every change that did not hold after the adjustment for many comparisons, as one that can be chance.
chance as (
    select
        m.repository,
        m.day,
        count(*) filter (where c.holds is null) as missing,
        count(*) filter (where not c.holds) as not_held,
        format('The study compares many months, so the {} {} can also be chance.',
            if(not_held = 1, 'change', 'changes'),
            string_agg(format('from {} to {}', strftime(m.first, '%B'), strftime(m.second, '%B')), ' and ' order by m.first)
                filter (where not c.holds)) as words
    from month_changes as m
    left join {{ ref('rate_comparisons') }} as c
        on c.family = m.family and c.project = m.repository
        and c.first = strftime(m.first, '%Y-%m') and c.second = strftime(m.second, '%Y-%m')
    group by m.repository, m.day
)

select n.repository, n.day, e.words
from {{ ref('report_trend_notes') }} as n
left join expected as e on e.repository = n.repository and e.day = n.day
where e.words is null or not contains(n.note, e.words)

union all

-- Also a note that says so without a comparison that did not hold.
select n.repository, n.day, coalesce(c.words, 'No comparison of months for this note')
from {{ ref('report_trend_notes') }} as n
left join chance as c on c.repository = n.repository and c.day = n.day
where c.missing > 0
    or contains(n.note, 'can also be chance') <> (coalesce(c.not_held, 0) > 0)
    or (c.not_held > 0 and not contains(n.note, c.words))
