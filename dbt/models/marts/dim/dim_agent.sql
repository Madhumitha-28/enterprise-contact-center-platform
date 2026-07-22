select
    agent_id,
    agent_name,
    team,
    tenure_months,
    hire_date
from {{ ref('stg_agents') }}