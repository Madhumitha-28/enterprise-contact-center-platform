-- Source-to-Target Reconciliation
-- Confirms that every date loaded into staging also made it into Gold,
-- and flags any date present in one layer but missing from the other.
-- This catches partial pipeline failures (e.g. PySpark succeeded but
-- the dbt incremental load for that date silently didn't run).

select
    coalesce(s.date_key, g.date_key) as date_key,
    s.staging_count,
    g.gold_count
from (
    select date_key, count(*) as staging_count
    from staging.fact_interaction
    group by date_key
) s
full outer join (
    select date_key, count(*) as gold_count
    from public.fact_interaction
    group by date_key
) g on s.date_key = g.date_key
where s.date_key is null       -- exists in gold but not staging (shouldn't happen)
   or g.date_key is null       -- exists in staging but not gold (dbt run missed this date)
order by date_key;