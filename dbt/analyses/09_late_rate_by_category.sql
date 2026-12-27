-- Which product categories are late most often? (at least 500 evaluable orders)
with order_category as (
    select distinct
        i.order_id,
        p.category,
        i.is_late
    from {{ ref('fct_order_items') }} as i
    inner join {{ ref('dim_products') }} as p on i.product_id = p.product_id
)

select
    category,
    count(is_late) as evaluated_orders,
    count(*) filter (where is_late) as late_orders,
    round(count(*) filter (where is_late) * 100.0 / nullif(count(is_late), 0), 1) as pct_late
from order_category
group by category
having count(is_late) >= 500
order by pct_late desc
limit 10
