select
    sum(case when days_past_due > 30 then balance else 0 end) as par30_balance,
    sum(balance) as outstanding_balance,
    round(
        sum(case when days_past_due > 30 then balance else 0 end) / sum(balance),
        4
    ) as par30
from {{ ref('fct_installments') }}
where balance > 0