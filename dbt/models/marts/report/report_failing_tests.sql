-- The tests that failed at random most often in the last four weeks of each project.
select repository, test, failed_runs, pull_requests, last_failure::date as last_day, rank
from {{ ref('rerun_random_failure_tests') }}
