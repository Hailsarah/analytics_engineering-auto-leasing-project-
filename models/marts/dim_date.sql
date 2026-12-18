with spine as (
    {{ dbt_utils.date_spine(
        datepart="day",
        start_date="cast('2024-01-01' as date)",
        end_date="cast('2033-01-01' as date)"
    ) }}
),
dates as (
select cast(strftime(date_day, '%Y%m%d') as integer) as date_key, cast(date_day as date) as full_date
, extract(year from date_day) as year, extract(month from date_day) as month
,extract(dow from date_day) in (0, 6) as is_weekend
from spine)

select * from dates