
  
    

  create  table "contact_center"."public"."dim_agent__dbt_tmp"
  
  
    as
  
  (
    select
    agent_id,
    agent_name,
    team,
    tenure_months,
    hire_date
from "contact_center"."public"."stg_agents"
  );
  