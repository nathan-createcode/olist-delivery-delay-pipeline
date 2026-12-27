-- Top sellers by late rate, with their late-handover rate and the national baseline
with baseline as (
    select
        round(sum(handover_late) * 100.0 / nullif(sum(handover_evaluated), 0), 1) as all_sellers_pct_late_handover
    from {{ ref('mart_delivery_by_seller') }}
)

select
    s.seller_id,
    s.seller_city,
    s.seller_state,
    s.late_orders,
    s.evaluated_orders,
    round(s.late_rate * 100, 1) as pct_late,
    s.handover_late,
    s.handover_evaluated,
    round(s.handover_late_rate * 100, 1) as pct_late_handover,
    b.all_sellers_pct_late_handover
from {{ ref('mart_delivery_by_seller') }} as s
cross join baseline as b
where s.meets_min_orders
order by s.late_rate desc
limit 10
