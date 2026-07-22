
  
    

  create  table "contact_center"."public"."dim_queue__dbt_tmp"
  
  
    as
  
  (
    select
    queue_id,
    queue_name,
    sla_threshold_seconds
from "contact_center"."public"."stg_queues"
  );
  