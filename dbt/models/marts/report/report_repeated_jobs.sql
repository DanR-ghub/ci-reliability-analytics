-- The ten jobs of each project that most often start again in partial reruns.
-- Jobs under a minute mostly collect the results of other jobs and start again every time, so they are left out.
select
    repository,
    job_name as job,
    repeated_in as reruns_with_job,
    partial_reruns,
    row_number() over (partition by repository order by repeated_in desc, job_name) as rank
from {{ ref('rerun_repeated_jobs') }}
where median_seconds >= 60
qualify rank <= 10
