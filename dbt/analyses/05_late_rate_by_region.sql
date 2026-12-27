-- Which of the 5 regions is late most often?
select
    customer_region,
    count(*) as states,
    sum(evaluated_orders) as evaluated_orders,
    sum(late_orders) as late_orders,
    round(sum(late_orders) * 100.0 / nullif(sum(evaluated_orders), 0), 1) as pct_late
from {{ ref('mart_delivery_by_region') }}
group by customer_region
order by pct_late desc
