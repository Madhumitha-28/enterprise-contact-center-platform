
# Data Dictionary — Enterprise Contact Center Analytics Platform
 
## fact_interaction
 
Grain: one row per customer interaction (call or chat).
 
| Column | Type | Description |
|---|---|---|
| interaction_id | string (PK) | Unique identifier for the interaction |
| interaction_type | string | `Call` or `Chat` |
| date_key | int (FK → dim_date) | Date the interaction occurred |
| agent_id | string (FK → dim_agent) | Agent who handled the interaction |
| customer_id | string (FK → dim_customer) | Customer involved |
| queue_id | string (FK → dim_queue) | Queue the interaction was routed through |
| talk_time_seconds | int | Active talk/chat duration |
| hold_time_seconds | int | Time customer was on hold |
| wrap_time_seconds | int | Post-interaction wrap-up time |
| handle_time_seconds | int | Derived: talk + hold + wrap |
| resolution_status | string | `Resolved`, `Escalated`, `Unresolved` |
| csat_score | int (1–5, nullable) | Customer satisfaction score, if survey completed |
| fraud_flag | boolean | Whether the interaction was flagged for potential fraud |
| sla_breached | boolean | Whether the interaction exceeded queue-specific SLA |
| created_at | timestamp | Interaction start timestamp |
 
## dim_agent
 
| Column | Type | Description |
|---|---|---|
| agent_id | string (PK) | Unique agent identifier |
| agent_name | string | Agent's name (synthetic) |
| team | string | Team the agent belongs to |
| tenure_months | int | Months of tenure at time of interaction |
| hire_date | date | Agent hire date |
 
## dim_customer
 
| Column | Type | Description |
|---|---|---|
| customer_id | string (PK) | Unique customer identifier |
| account_type | string | `Checking`, `Savings`, `Brokerage`, `Credit` |
| account_tenure_months | int | Months since account opened |
| region | string | Customer's region |
 
## dim_queue
 
| Column | Type | Description |
|---|---|---|
| queue_id | string (PK) | Unique queue identifier |
| queue_name | string | `Card Disputes`, `Loan Servicing`, `Trading Support`, `Fraud & Security`, `Account Access`, `General Billing` |
| sla_threshold_seconds | int | Target handle time SLA for this queue |
 
## dim_date
 
Standard calendar dimension, one row per day.
 
| Column | Type | Description |
|---|---|---|
| date_key | int (PK) | YYYYMMDD integer key |
| full_date | date | Calendar date |
| year | int | Year |
| month | int | Month number |
| month_name | string | Month name |
| day_of_week | string | Day name |
| is_weekend | boolean | Whether the date falls on a weekend |
 
