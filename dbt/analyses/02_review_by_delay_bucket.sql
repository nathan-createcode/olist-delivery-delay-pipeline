-- How do reviews change with every extra day of delay?
with buckets as (
    select
        case
            when delay_days <= -8 then '1. 8+ days early'
            when delay_days between -7 and -1 then '2. 1-7 days early'
            when delay_days = 0 then '3. on the estimated day'
            when delay_days between 1 and 3 then '4. 1-3 days late'
            when delay_days between 4 and 7 then '5. 4-7 days late'
            else '6. 8+ days late'
        end as delivery_bucket,
        review_score
    from {{ ref('fct_orders') }}
    where delay_days is not null
)

select
    delivery_bucket,
    count(*) as orders,
    round(count(*) * 100.0 / sum(count(*)) over (), 1) as pct_of_orders,
    round(avg(review_score), 2) as avg_review,
    round(count(*) filter (where review_score <= 2) * 100.0 / nullif(count(review_score), 0), 1) as pct_low_review
from buckets
group by delivery_bucket
order by delivery_bucket
