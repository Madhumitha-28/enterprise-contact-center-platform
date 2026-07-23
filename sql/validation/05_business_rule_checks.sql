-- Business Rule Verification
-- Each check below maps directly to a rule in BusinessRules.md.
-- Any row returned is a genuine business rule violation.

-- Rule 1: handle_time_seconds must equal talk + hold + wrap
select
    'handle_time_mismatch' as rule_violated,
    interaction_id,
    talk_time_seconds,
    hold_time_seconds,
    wrap_time_seconds,
    handle_time_seconds,
    (talk_time_seconds + hold_time_seconds + wrap_time_seconds) as expected_handle_time
from public.fact_interaction
where handle_time_seconds != (talk_time_seconds + hold_time_seconds + wrap_time_seconds)

union all

-- Rule 2: csat_score, when present, must be between 1 and 5
select
    'csat_out_of_range',
    interaction_id,
    csat_score, null, null, null, null
from public.fact_interaction
where csat_score is not null
  and (csat_score < 1 or csat_score > 5)

union all

-- Rule 3: fraud_flag = true must be routed through the Fraud & Security queue (Q004)
select
    'fraud_flag_wrong_queue',
    f.interaction_id,
    null, null, null, null, null
from public.fact_interaction f
where f.fraud_flag = true
  and f.queue_id != 'Q004'

union all

-- Rule 4: resolution_status must be one of the three valid values
select
    'invalid_resolution_status',
    interaction_id,
    null, null, null, null, null
from public.fact_interaction
where resolution_status not in ('Resolved', 'Escalated', 'Unresolved')

union all

-- Rule 5: sla_breached must correctly reflect handle_time vs the queue's threshold
select
    'sla_breached_incorrect',
    f.interaction_id,
    f.handle_time_seconds,
    q.sla_threshold_seconds,
    null, null, null
from public.fact_interaction f
join public.dim_queue q on f.queue_id = q.queue_id
where f.sla_breached != (f.handle_time_seconds > q.sla_threshold_seconds);