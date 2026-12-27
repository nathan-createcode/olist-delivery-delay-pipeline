select
    i.order_id,
    i.order_item_id,
    i.product_id,
    i.seller_id,
    i.shipping_limit_date,
    i.price,
    i.freight_value,
    f.customer_id,
    f.purchase_date,
    f.is_late,
    o.order_delivered_carrier_date > i.shipping_limit_date as is_late_handover
from {{ ref('stg_olist__order_items') }} as i
left join {{ ref('fct_orders') }} as f on i.order_id = f.order_id
left join {{ ref('stg_olist__orders') }} as o on i.order_id = o.order_id
