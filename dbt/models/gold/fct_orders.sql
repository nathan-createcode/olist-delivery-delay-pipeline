with items as (
    select
        order_id,
        count(*) as item_count,
        sum(price) as total_price,
        sum(freight_value) as total_freight
    from {{ ref('stg_olist__order_items') }}
    group by order_id
),

payments as (
    select
        order_id,
        sum(payment_value) as total_payment
    from {{ ref('stg_olist__order_payments') }}
    group by order_id
),

reviews_ranked as (
    select
        order_id,
        review_score,
        row_number() over (
            partition by order_id
            order by
                review_creation_date desc,
                review_answer_timestamp desc,
                review_id desc
        ) as rn
    from {{ ref('stg_olist__order_reviews') }}
),

reviews as (
    select
        order_id,
        review_score
    from reviews_ranked
    where rn = 1
),

orders_joined as (
    select
        o.order_id,
        o.customer_id,
        o.order_status,
        o.order_purchase_timestamp::date as purchase_date,
        o.order_estimated_delivery_date::date as estimated_date,
        o.order_delivered_customer_date::date as delivered_date,
        {{ dbt.datediff("o.order_estimated_delivery_date::date", "o.order_delivered_customer_date::date", "day") }} as delay_days,
        o.has_timestamp_anomaly,
        coalesce(items.item_count, 0) as item_count,
        items.total_price,
        items.total_freight,
        payments.total_payment,
        reviews.review_score
    from {{ ref('stg_olist__orders') }} as o
    left join items on o.order_id = items.order_id
    left join payments on o.order_id = payments.order_id
    left join reviews on o.order_id = reviews.order_id
)

select
    order_id,
    customer_id,
    order_status,
    purchase_date,
    estimated_date,
    delivered_date,
    delay_days,
    delay_days > 0 as is_late,
    has_timestamp_anomaly,
    item_count,
    total_price,
    total_freight,
    total_payment,
    review_score
from orders_joined
