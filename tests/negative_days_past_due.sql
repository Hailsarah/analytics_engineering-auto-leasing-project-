select *
from {{ ref('fct_installments') }}
where days_past_due < 0