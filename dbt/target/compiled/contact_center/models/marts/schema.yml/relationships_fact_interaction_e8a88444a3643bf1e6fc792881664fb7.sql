
    
    

with child as (
    select agent_id as from_field
    from "contact_center"."public"."fact_interaction"
    where agent_id is not null
),

parent as (
    select agent_id as to_field
    from "contact_center"."public"."dim_agent"
)

select
    from_field

from child
left join parent
    on child.from_field = parent.to_field

where parent.to_field is null


