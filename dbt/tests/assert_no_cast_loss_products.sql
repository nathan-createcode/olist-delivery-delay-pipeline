{% set daftar_kolom = [
    ['product_name_lenght', 'product_name_length'],
    ['product_description_lenght', 'product_description_length'],
    ['product_photos_qty', 'product_photos_qty'],
    ['product_weight_g', 'product_weight_g'],
    ['product_length_cm', 'product_length_cm'],
    ['product_height_cm', 'product_height_cm'],
    ['product_width_cm', 'product_width_cm']
] %}

select b.product_id
from {{ source('olist', 'olist_products_dataset') }} b
join {{ ref('stg_olist__products') }} s
    on b.product_id = s.product_id
where
{% for nama_bronze, nama_silver in daftar_kolom %}
    ({{ clean_text('b.' ~ nama_bronze) }} is not null and s.{{ nama_silver }} is null)
    {% if not loop.last %} or {% endif %}
{% endfor %}