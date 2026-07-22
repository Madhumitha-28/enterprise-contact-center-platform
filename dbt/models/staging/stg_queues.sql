select
    queue_id,
    queue_name,
    sla_threshold_seconds
from {{ source('staging', 'queues') }}