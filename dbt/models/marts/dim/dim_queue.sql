select
    queue_id,
    queue_name,
    sla_threshold_seconds
from {{ ref('stg_queues') }}