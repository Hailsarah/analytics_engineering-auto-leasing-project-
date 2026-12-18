

select *
from(
    select
        customer_id, name as customer_name, risk_segment, city,cast(updated_at as date) as updated_at,
       lead(updated_at) over (partition by customer_id order by updated_at) as valid_to
    from {{ ref('customers') }}
) as updated_customers

