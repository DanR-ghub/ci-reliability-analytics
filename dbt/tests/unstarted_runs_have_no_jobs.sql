{{ config(enabled=var('rerun_kpis', false), tags=['rerun_kpis']) }}

select run_id from {{ source('rerun_input', 'unstarted_runs') }}
where run_id in (select run_id from {{ source('rerun_input', 'jobs') }})
    or run_id in (select run_id from {{ source('rerun_input', 'failed_jobs') }})
