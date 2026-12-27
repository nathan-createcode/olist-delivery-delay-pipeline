-- When were deliveries late? (months with at least 100 evaluable orders)
select
    date_trunc('month', purchase_date)::date as purchase_month,
    count(*) as total_orders,
    count(is_late) as evaluated_orders,
    count(*) filter (where is_late) as late_orders,
    round(count(*) filter (where is_late) * 100.0 / nullif(count(is_late), 0), 1) as pct_late
from {{ ref('fct_orders') }}
group by 1
having count(is_late) >= 100
order by 1
