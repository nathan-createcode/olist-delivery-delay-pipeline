select
    order_id,
    delay_days,
    delivered_date,
    is_late
from {{ ref('fct_orders') }}
where
    is_late is distinct from (delay_days > 0)
    or (delivered_date is null) is distinct from (is_late is null)
