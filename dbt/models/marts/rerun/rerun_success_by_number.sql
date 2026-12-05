-- Success of the first rerun, and of the second one when the first rerun also failed.
select
    repository,
    workflow_id,
    rerun_number,
    count(*) as reruns,
    count(*) filter (where conclusion = 'success') as successful_reruns
from {{ ref('reruns_after_failure') }}
where rerun_number <= 2 and previous_conclusion = 'failure'
group by all
