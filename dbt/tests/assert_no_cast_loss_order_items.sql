{% set daftar_kolom = ['shipping_limit_date', 'price', 'freight_value'] %}

select b.order_id, b.order_item_id
from {{ source('olist', 'olist_order_items_dataset') }} b
join {{ ref('stg_olist__order_items') }} s
    on b.order_id = s.order_id
    and b.order_item_id::integer = s.order_item_id
where
{% for nama in daftar_kolom %}
    ({{ clean_text('b.' ~ nama) }} is not null and s.{{ nama }} is null)
    {% if not loop.last %} or {% endif %}
{% endfor %}