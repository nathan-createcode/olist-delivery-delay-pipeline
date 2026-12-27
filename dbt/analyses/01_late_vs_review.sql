-- Do late orders get worse reviews?
select
    is_late,
    count(*) as total_orders,
    count(review_score) as reviewed_orders,
    round(avg(review_score), 2) as avg_review,
    round(count(*) filter (where review_score <= 2) * 100.0 / nullif(count(review_score), 0), 1) as pct_low_review
from {{ ref('fct_orders') }}
where is_late is not null
group by is_late
order by is_late
