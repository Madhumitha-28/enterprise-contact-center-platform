
    
    

select
    interaction_id as unique_field,
    count(*) as n_records

from "contact_center"."public"."fact_interaction"
where interaction_id is not null
group by interaction_id
having count(*) > 1


