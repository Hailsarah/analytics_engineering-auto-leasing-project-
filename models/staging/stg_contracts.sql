select
contract_id, customer_id, branch_city, asset_type,  price as asset_price, down_payment,
principal, flat_rate, tenor_months, cast(start_date as date)  as start_date
 from {{ ref('contracts') }}