select contract_id, installment_no, cast(due_date as date) as due_date, amount_due
from {{ ref('installments') }}
