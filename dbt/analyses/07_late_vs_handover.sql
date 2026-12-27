-- Seller or carrier? Late rate by whether the seller handed over on time
with orders as (
    select
        order_id,
        bool_or(is_late) as is_late,
        bool_or(is_late_handover) as is_late_handover
    from {{ ref('fct_order_items') }}
    group by order_id
)

select
    case when is_late_handover then 'handed to carrier late' else 'handed to carrier on time' end as handover,
    count(*) as orders,
    count(*) filter (where is_late) as late_orders,
    round(count(*) filter (where is_late) * 100.0 / count(*), 1) as pct_late,
    round(count(*) filter (where is_late) * 100.0 / sum(count(*) filter (where is_late)) over (), 1) as pct_of_all_late
from orders
where is_late is not null
  and is_late_handover is not null
group by 1
order by 1
