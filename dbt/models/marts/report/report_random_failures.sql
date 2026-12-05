-- Jobs that failed and then passed on the same commit, ranked within each project. Jobs under a minute are left out.
select
    repository,
    job_name as job,
    failures_run_again as failed_runs,
    random_failures as passed_runs,
    row_number() over (partition by repository order by random_failures desc, job_name) as rank
from {{ ref('rerun_random_failures') }}
where median_seconds >= 60
