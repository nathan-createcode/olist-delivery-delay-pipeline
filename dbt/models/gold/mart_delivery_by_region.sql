with summary as (
    select
        c.customer_state,
        c.customer_region,
        count(*) as total_orders,
        count(f.is_late) as evaluated_orders,
        count(*) filter (where f.is_late is true) as late_orders
    from {{ ref('fct_orders') }} as f
    left join {{ ref('dim_customers') }} as c on f.customer_id = c.customer_id
    group by
        c.customer_state,
        c.customer_region
)

select
    customer_state,
    customer_region,
    total_orders,
    evaluated_orders,
    late_orders,
    late_orders::numeric / nullif(evaluated_orders, 0) as late_rate
from summary
