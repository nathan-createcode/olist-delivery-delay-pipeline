with s as (
    select * from {{ ref('stg_olist__sellers') }}
),

r as (
    select * from {{ ref('seed_state_region') }}
)

select
    s.seller_id,
    s.seller_zip_code_prefix,
    s.seller_city,
    s.seller_state,
    r.region as seller_region
from s
left join r on s.seller_state = r.state_code
