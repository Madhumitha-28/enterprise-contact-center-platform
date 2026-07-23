-- Null Checks
-- Per BusinessRules.md, these fields must never be null in fact_interaction.
-- Any row returned here is a data quality violation.

select
    interaction_id,
    interaction_type,
    date_key,
    agent_id,
    customer_id,
    queue_id,
    talk_time_seconds,
    hold_time_seconds,
    wrap_time_seconds,
    handle_time_seconds
from public.fact_interaction
where interaction_id is null
   or interaction_type is null
   or date_key is null
   or agent_id is null
   or customer_id is null
   or queue_id is null
   or talk_time_seconds is null
   or hold_time_seconds is null
   or wrap_time_seconds is null
   or handle_time_seconds is null;