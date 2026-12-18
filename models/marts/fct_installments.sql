with payments_agg as (
    select
        contract_id,
        installment_no,
        sum(amount_paid) as amount_paid,
        max(paid_date)   as last_paid_date
    from {{ ref('stg_payments') }}
    group by contract_id, installment_no
),
installments_paid as (
    select
        i.contract_id,
        i.installment_no,
        i.due_date,
        i.amount_due,
        coalesce(p.amount_paid, 0) as amount_paid,
        p.last_paid_date
    from {{ ref('stg_installments') }} as i
    left join payments_agg as p
        on  i.contract_id    = p.contract_id
        and i.installment_no = p.installment_no
),
enriched as (
    select
        *,
        amount_due - amount_paid as balance,
       case when balance > 0 and due_date < date '{{ var("as_of_date") }}' 
                            then date_diff('day', due_date, date '{{ var("as_of_date") }}') else 0 end as   days_past_due,
        case when balance = 0 then 'paid'
                     when amount_paid > 0 and balance > 0 then 'partial'
                     when amount_paid = 0 and due_date < date '{{ var("as_of_date") }}' then 'overdue'
                     else 'unpaid'
                     end as status
    from installments_paid
)
 , fct_installments as (
    select
        enr.*,
        cont.contract_key,
        cust.customer_key,
        d.date_key as due_date_key
    from enriched as enr
    left join {{ ref('dim_contract') }} as cont
        on enr.contract_id = cont.contract_id
    left join {{ ref('dim_customer') }} as cust
        on  cont.customer_id = cust.customer_id
        and enr.due_date >= cust.valid_from
        and enr.due_date <  cust.valid_to
    left join {{ ref('dim_date') }} as d
        on enr.due_date = d.full_date
)

select * from fct_installments