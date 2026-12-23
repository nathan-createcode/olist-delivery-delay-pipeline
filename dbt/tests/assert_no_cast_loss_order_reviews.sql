{% set daftar_kolom = ['review_score', 'review_creation_date', 'review_answer_timestamp'] %}

select b.review_id, b.order_id
from {{ source('olist', 'olist_order_reviews_dataset') }} b
join {{ ref('stg_olist__order_reviews') }} s
    on b.review_id = s.review_id
    and b.order_id = s.order_id
where
{% for nama in daftar_kolom %}
    ({{ clean_text('b.' ~ nama) }} is not null and s.{{ nama }} is null)
    {% if not loop.last %} or {% endif %}
{% endfor %}