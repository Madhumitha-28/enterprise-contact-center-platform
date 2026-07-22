
    
    

select
    agent_id as unique_field,
    count(*) as n_records

from "contact_center"."public"."dim_agent"
where agent_id is not null
group by agent_id
having count(*) > 1


