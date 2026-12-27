with hitungan as (
    select
        'orders' as nama_tabel,
        (select count(*) from {{ ref('fct_orders') }}) as jumlah_gold,
        (select count(*) from {{ ref('stg_olist__orders') }}) as jumlah_silver

    union all

    select
        'order_items' as nama_tabel,
        (select count(*) from {{ ref('fct_order_items') }}) as jumlah_gold,
        (select count(*) from {{ ref('stg_olist__order_items') }}) as jumlah_silver
)

select *
from hitungan
where jumlah_gold != jumlah_silver
