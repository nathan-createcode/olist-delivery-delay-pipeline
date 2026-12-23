{% set daftar_kolom_waktu = [
    'order_purchase_timestamp',
    'order_approved_at',
    'order_delivered_carrier_date',
    'order_delivered_customer_date',
    'order_estimated_delivery_date'
] %}

select b.order_id
from {{ source('olist', 'olist_orders_dataset') }} b
join {{ ref('stg_olist__orders') }} s
    on b.order_id = s.order_id
where
{% for nama in daftar_kolom_waktu %}
    ({{ clean_text('b.' ~ nama) }} is not null and s.{{ nama }} is null)
    {% if not loop.last %} or {% endif %}
{% endfor %}