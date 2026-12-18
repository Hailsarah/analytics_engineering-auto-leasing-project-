select {{ dbt_utils.generate_surrogate_key(['customer_id', 'updated_at']) }} as customer_key, customer_id, customer_name, risk_segment, city, 
updated_at as valid_from, coalesce(valid_to, date '9999-12-31') as valid_to
from {{ ref('stg_customers') }}