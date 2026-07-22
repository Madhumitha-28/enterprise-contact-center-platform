
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select date_key
from "contact_center"."public"."fact_interaction"
where date_key is null



  
  
      
    ) dbt_internal_test