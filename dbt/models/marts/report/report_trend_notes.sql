-- Why the trend of a project changed, with the month in which the change shows. Only projects in the data.
select
    repository,
    day,
    date_trunc('month', date_trunc('week', day) + interval 3 day)::date as month,
    note,
    link
from {{ ref('trend_notes') }}
where repository in (select repository from {{ ref('report_months') }})
