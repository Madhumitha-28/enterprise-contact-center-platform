
  create view "contact_center"."public"."stg_queues__dbt_tmp"
    
    
  as (
    select
    queue_id,
    queue_name,
    sla_threshold_seconds
from "contact_center"."staging"."queues"
  );