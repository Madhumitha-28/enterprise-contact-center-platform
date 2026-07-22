
    
    

select
    queue_id as unique_field,
    count(*) as n_records

from "contact_center"."public"."dim_queue"
where queue_id is not null
group by queue_id
having count(*) > 1


