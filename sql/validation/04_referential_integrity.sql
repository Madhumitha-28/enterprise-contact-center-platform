-- Referential Integrity
-- Every fact_interaction row must have a valid match in each dimension.
-- Any row returned here is "orphaned" - a broken join upstream, or a
-- late-arriving dimension record.

select 'missing_agent' as issue_type, f.interaction_id, f.agent_id as missing_key
from public.fact_interaction f
left join public.dim_agent d on f.agent_id = d.agent_id
where d.agent_id is null

union all

select 'missing_customer', f.interaction_id, f.customer_id
from public.fact_interaction f
left join public.dim_customer d on f.customer_id = d.customer_id
where d.customer_id is null

union all

select 'missing_queue', f.interaction_id, f.queue_id
from public.fact_interaction f
left join public.dim_queue d on f.queue_id = d.queue_id
where d.queue_id is null

union all

select 'missing_date', f.interaction_id, f.date_key::varchar
from public.fact_interaction f
left join public.dim_date d on f.date_key = d.date_key
where d.date_key is null;