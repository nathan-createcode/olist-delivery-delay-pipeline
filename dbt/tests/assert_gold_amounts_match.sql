with gold as (
    select
        sum(total_price) as gold_price,
        sum(total_freight) as gold_freight,
        sum(total_payment) as gold_payment
    from {{ ref('fct_orders') }}
),

silver as (
    select
        (select sum(price) from {{ ref('stg_olist__order_items') }}) as silver_price,
        (select sum(freight_value) from {{ ref('stg_olist__order_items') }}) as silver_freight,
        (select sum(payment_value) from {{ ref('stg_olist__order_payments') }}) as silver_payment
)

select *
from gold
cross join silver
where
    gold.gold_price is distinct from silver.silver_price
    or gold.gold_freight is distinct from silver.silver_freight
    or gold.gold_payment is distinct from silver.silver_payment
