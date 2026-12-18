select
    d.year,
    d.month,
    round(sum(f.amount_paid) / sum(f.amount_due), 4) as collection_rate,
    count(*) as installments
from {{ ref('fct_installments') }} as f
join {{ ref('dim_date') }} as d
    on f.due_date_key = d.date_key
where f.due_date < date '{{ var("as_of_date") }}'
group by 1, 2
order by 1, 2