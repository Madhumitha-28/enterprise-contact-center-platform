{{
    config(
        materialized='incremental',
        unique_key='interaction_id',
        incremental_strategy='delete+insert'
    )
}}

select
    interaction_id,
    interaction_type,
    date_key,
    agent_id,
    customer_id,
    queue_id,
    talk_time_seconds,
    hold_time_seconds,
    wrap_time_seconds,
    handle_time_seconds,
    resolution_status,
    csat_score,
    fraud_flag,
    sla_breached,
    created_at
from {{ ref('stg_interactions') }}

{% if is_incremental() %}
    {% if var('run_date_key', none) is not none %}
    -- Airflow passed a specific date (as YYYYMMDD int) - only process that partition
    where date_key = {{ var('run_date_key') }}
    {% else %}
    -- No date passed (e.g. manual `dbt run`) - fall back to a high-water mark,
    -- only pulling dates not already loaded, rather than rebuilding everything
    where date_key > (select coalesce(max(date_key), 0) from {{ this }})
    {% endif %}
{% endif %}