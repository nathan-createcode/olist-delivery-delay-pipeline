{% set daftar_kolom = ['payment_installments', 'payment_value'] %}

select b.order_id, b.payment_sequential
from {{ source('olist', 'olist_order_payments_dataset') }} b
join {{ ref('stg_olist__order_payments') }} s
    on b.order_id = s.order_id
    and b.payment_sequential::integer = s.payment_sequential
where
{% for nama in daftar_kolom %}
    ({{ clean_text('b.' ~ nama) }} is not null and s.{{ nama }} is null)
    {% if not loop.last %} or {% endif %}
{% endfor %}