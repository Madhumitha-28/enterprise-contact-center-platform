-- Record Count Reconciliation
-- Confirms the number of interactions loaded into staging matches
-- the number present in the Gold fact table, per date.
-- Any row returned here means data was lost or duplicated between
-- staging and the Gold layer for that date.

select
    s.date_key,
    s.staging_count,
    g.gold_count,
    s.staging_count - g.gold_count as difference
from (
    select date_key, count(*) as staging_count
    from staging.fact_interaction
    group by date_key
) s
join (
    select date_key, count(*) as gold_count
    from public.fact_interaction
    group by date_key
) g on s.date_key = g.date_key
where s.staging_count != g.gold_count
order by s.date_key;