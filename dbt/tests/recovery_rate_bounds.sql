select fixture
from {{ ref('recovery_rate') }}
where recovered_runs > initially_failed_runs
    or initially_failed_runs > runs
    or (initially_failed_runs = 0 and recovery_rate is not null)
    or (initially_failed_runs > 0 and (recovery_rate is null or recovery_rate not between 0 and 1))
