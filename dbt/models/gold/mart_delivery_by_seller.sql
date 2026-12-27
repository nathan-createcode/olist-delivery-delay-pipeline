with seller_orders as (
    select
        seller_id,
        order_id,
        bool_or(is_late) as is_late,
        bool_or(is_late_handover) as is_late_handover
    from {{ ref('fct_order_items') }}
    group by
        seller_id,
        order_id
),

summary as (
    select
        seller_id,
        count(*) as total_orders,
        count(is_late) as evaluated_orders,
        count(*) filter (where is_late is true) as late_orders,
        count(is_late_handover) as handover_evaluated,
        count(*) filter (where is_late_handover is true) as handover_late
    from seller_orders
    group by seller_id
)

select
    s.seller_id,
    d.seller_city,
    d.seller_state,
    d.seller_region,
    s.total_orders,
    s.evaluated_orders,
    s.late_orders,
    s.handover_evaluated,
    s.handover_late,
    s.late_orders::numeric / nullif(s.evaluated_orders, 0) as late_rate,
    s.handover_late::numeric / nullif(s.handover_evaluated, 0) as handover_late_rate,
    s.evaluated_orders >= {{ var('min_orders_for_ranking') }} as meets_min_orders
from summary as s
left join {{ ref('dim_sellers') }} as d on s.seller_id = d.seller_id
