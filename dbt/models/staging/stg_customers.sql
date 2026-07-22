select
    customer_id,
    account_type,
    account_tenure_months,
    region
from {{ source('staging', 'customers') }}