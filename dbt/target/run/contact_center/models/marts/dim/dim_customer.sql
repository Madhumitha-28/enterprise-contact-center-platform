
  
    

  create  table "contact_center"."public"."dim_customer__dbt_tmp"
  
  
    as
  
  (
    select
    customer_id,
    account_type,
    account_tenure_months,
    region
from "contact_center"."public"."stg_customers"
  );
  