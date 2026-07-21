

Businessrules · MD
# Business Rules — Enterprise Contact Center Analytics Platform
 
## Handle Time Calculation
 
`handle_time_seconds = talk_time_seconds + hold_time_seconds + wrap_time_seconds`
 
Every interaction must satisfy this identity exactly. A mismatch indicates a data quality issue upstream (e.g., a component not captured correctly at source).
 
## SLA Breach
 
An interaction is marked `sla_breached = true` when:
 
`handle_time_seconds > dim_queue.sla_threshold_seconds`
 
SLA thresholds vary by queue — e.g., Fraud & Security may have a tighter SLA than General Billing, reflecting real urgency differences.
 
## CSAT Score Validity
 
`csat_score`, when present, must be an integer between 1 and 5 inclusive. CSAT is nullable — not every interaction receives a completed survey — but any non-null value outside this range is a data quality violation.
 
## Fraud Flag Integrity
 
Any interaction with `fraud_flag = true` must be routed through the `Fraud & Security` queue. A fraud-flagged interaction in any other queue indicates a routing or tagging error.
 
## Referential Integrity
 
Every `fact_interaction` row must have a valid, non-null foreign key match in each dimension:
- `agent_id` → exists in `dim_agent`
- `customer_id` → exists in `dim_customer`
- `queue_id` → exists in `dim_queue`
- `date_key` → exists in `dim_date`
Orphaned fact rows (no matching dimension record) are a critical validation failure — they indicate either a late-arriving dimension or a broken join upstream.
 
## Duplicate Detection
 
`interaction_id` must be unique across `fact_interaction`. Duplicate interaction IDs indicate a reprocessing or upstream deduplication failure in the Silver layer.
 
## Null Checks on Required Fields
 
The following fields must never be null:
- `interaction_id`
- `interaction_type`
- `date_key`
- `agent_id`
- `customer_id`
- `queue_id`
- `talk_time_seconds`, `hold_time_seconds`, `wrap_time_seconds`, `handle_time_seconds`
`csat_score` is the one explicitly nullable field in the fact table (see above).
 
## Source-to-Target Reconciliation
 
The count of interactions in the Silver Parquet layer for a given day must match the count of `fact_interaction` rows in the Gold layer for that same day. A mismatch indicates data loss somewhere in the Postgres load or dbt transformation steps.
 
## Resolution Status Validity
 
`resolution_status` must be one of: `Resolved`, `Escalated`, `Unresolved`. Any other value is a categorical data quality violation, likely from an upstream schema drift or Faker generation bug.
 

