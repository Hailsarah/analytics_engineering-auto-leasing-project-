select {{ dbt_utils.generate_surrogate_key(['contract_id']) }} as contract_key,
        contract_id, customer_id, branch_city, asset_type, asset_price,
        down_payment, principal, flat_rate, tenor_months, cast(start_date as date) as start_date        
from {{ ref('stg_contracts') }}


