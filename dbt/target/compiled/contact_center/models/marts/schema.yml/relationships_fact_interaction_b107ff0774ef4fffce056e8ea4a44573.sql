
    
    

with child as (
    select queue_id as from_field
    from "contact_center"."public"."fact_interaction"
    where queue_id is not null
),

parent as (
    select queue_id as to_field
    from "contact_center"."public"."dim_queue"
)

select
    from_field

from child
left join parent
    on child.from_field = parent.to_field

where parent.to_field is null


