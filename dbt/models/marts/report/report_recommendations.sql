-- What each project should do, in the order to do it, and the numbers behind it.
select repository, priority, recommendation, reason
from {{ ref('rerun_recommendations') }}
