
  create view "contact_center"."public"."stg_customers__dbt_tmp"
    
    
  as (
    select
    customer_id,
    account_type,
    account_tenure_months,
    region
from "contact_center"."staging"."customers"
  );