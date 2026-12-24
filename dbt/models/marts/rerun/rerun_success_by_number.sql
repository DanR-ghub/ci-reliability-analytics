-- Success of the first rerun, and of the second and third ones when every rerun before them failed.
select
    repository,
    workflow_id,
    rerun_number,
    count(*) as reruns,
    count(*) filter (where conclusion = 'success') as successful_reruns
from {{ ref('reruns_after_failure') }}
where rerun_number <= 3 and failed_before
group by all
