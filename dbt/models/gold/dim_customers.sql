with c as (
    select * from {{ ref('stg_olist__customers') }}
),

r as (
    select * from {{ ref('seed_state_region') }}
)

select
    c.customer_id,
    c.customer_unique_id,
    c.customer_zip_code_prefix,
    c.customer_city,
    c.customer_state,
    r.region as customer_region
from c
left join r on c.customer_state = r.state_code
