-- Reruns of failed runs that kept other jobs from the previous attempt.
select repository, run_id, run_attempt
from {{ ref('rerun_partial_reruns') }}
