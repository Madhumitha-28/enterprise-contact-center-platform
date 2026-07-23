-- Duplicate Detection
-- interaction_id must be unique in the Gold fact table.
-- Any row returned here is a duplicate that slipped through
-- PySpark's dedup step and dbt's incremental delete+insert logic.

select
    interaction_id,
    count(*) as occurrence_count
from public.fact_interaction
group by interaction_id
having count(*) > 1
order by occurrence_count desc;