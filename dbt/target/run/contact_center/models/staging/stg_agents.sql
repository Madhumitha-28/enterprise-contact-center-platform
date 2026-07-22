
  create view "contact_center"."public"."stg_agents__dbt_tmp"
    
    
  as (
    select
    agent_id,
    agent_name,
    team,
    tenure_months,
    hire_date
from "contact_center"."staging"."agents"
  );