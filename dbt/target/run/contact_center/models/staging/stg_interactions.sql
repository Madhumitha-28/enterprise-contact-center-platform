
  create view "contact_center"."public"."stg_interactions__dbt_tmp"
    
    
  as (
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
from "contact_center"."staging"."fact_interaction"
  );