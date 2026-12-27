-- How many days were promised, and how many did delivery take?
select
    count(*) as delivered_orders,
    round(avg(estimated_date - purchase_date), 1) as avg_promised_days,
    round(avg(delivered_date - purchase_date), 1) as avg_actual_days,
    percentile_cont(0.5) within group (order by delivered_date - purchase_date) as median_actual_days,
    round(count(*) filter (where delay_days < 0) * 100.0 / count(*), 1) as pct_early,
    round(count(*) filter (where delay_days = 0) * 100.0 / count(*), 1) as pct_on_day,
    round(count(*) filter (where delay_days > 0) * 100.0 / count(*), 1) as pct_late
from {{ ref('fct_orders') }}
where delivered_date is not null
