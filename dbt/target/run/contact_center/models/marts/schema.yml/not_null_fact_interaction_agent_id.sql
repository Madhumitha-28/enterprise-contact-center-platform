
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select agent_id
from "contact_center"."public"."fact_interaction"
where agent_id is null



  
  
      
    ) dbt_internal_test