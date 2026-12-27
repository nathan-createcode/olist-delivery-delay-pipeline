with spine as (
    {{
        dbt_utils.date_spine(
            datepart="day",
            start_date="cast('" ~ var('gold_date_start') ~ "' as date)",
            end_date="cast('" ~ var('gold_date_end') ~ "' as date)"
        )
    }}
)

select
    cast(date_day as date) as date_day,
    cast(extract(year from date_day) as int) as tahun,
    cast(extract(quarter from date_day) as int) as kuartal,
    cast(extract(month from date_day) as int) as bulan,
    cast(extract(day from date_day) as int) as hari
from spine