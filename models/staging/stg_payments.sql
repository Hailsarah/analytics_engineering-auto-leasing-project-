select payment_id, contract_id, installment_no, cast(paid_date as date) as paid_date, amount_paid
from {{ ref('payments') }}
