-- Highest late rate vs most late orders: are they the same states?
select
    customer_state,
    customer_region,
    late_orders,
    evaluated_orders,
    round(late_rate * 100, 1) as pct_late,
    rank() over (order by late_rate desc) as rank_by_rate,
    rank() over (order by late_orders desc) as rank_by_volume
from {{ ref('mart_delivery_by_region') }}
order by late_orders desc
limit 10
