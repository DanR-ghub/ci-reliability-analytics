-- Each raw file that was loaded, with its origin and digest.
select
    path,
    source,
    collected_at,
    sha256
from {{ source('rerun_input', 'raw_files') }}
