-- What each project should do, and the numbers behind it.
select repository, recommendation, reason
from {{ ref('rerun_recommendations') }}
