import csv, random, calendar, datetime as dt, os

random.seed(42)
AS_OF = dt.date(2026, 12, 1)  # tanggal "hari ini" untuk data; dipakai juga di query PAR
os.makedirs("seeds", exist_ok=True)

CITIES = ["Bekasi", "Tangerang", "Tangerang Selatan", "Depok", "Bogor",
          "Jakarta Selatan", "Jakarta Timur", "Jakarta Barat", "Bandung"]
FIRST = ["Budi", "Sari", "Agus", "Dewi", "Rizky", "Nurul", "Hendra", "Fitri",
         "Andi", "Maya", "Yudi", "Rina", "Dimas", "Lia", "Wahyu", "Ayu"]
LAST = ["Santoso", "Pratama", "Wijaya", "Lestari", "Hidayat", "Saputra",
        "Kusuma", "Rahayu", "Nugroho", "Setiawan"]
ASSETS = {
    "motor": dict(price=(15e6, 30e6), tenors=[12, 18, 24], rate=(0.18, 0.28), weight=7),
    "mobil": dict(price=(150e6, 350e6), tenors=[36, 48, 60], rate=(0.08, 0.14), weight=3),
}

def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    y, mo = d.year + y, mo + 1
    return dt.date(y, mo, min(d.day, calendar.monthrange(y, mo)[1]))

def rnd_date(a, b):
    return a + dt.timedelta(days=random.randint(0, (b - a).days))

def write(name, header, rows):
    with open(f"seeds/{name}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

# 1. customers: event log, satu baris per perubahan
customer_rows, customer_ids = [], []
for i in range(1, 301):
    cid = f"C{i:04d}"
    name = f"{random.choice(FIRST)} {random.choice(LAST)}"
    city = random.choice(CITIES)
    seg = random.choices(["low", "medium", "high"], [5, 3, 2])[0]
    customer_ids.append(cid)
    customer_rows.append([cid, name, city, seg, "2024-01-01"])
    if random.random() < 0.12:  # 12% pelanggan pindah kota
        new_city = random.choice([c for c in CITIES if c != city])
        move = rnd_date(dt.date(2025, 6, 1), AS_OF)
        customer_rows.append([cid, name, new_city, seg, move.isoformat()])
write("customers", ["customer_id", "name", "city", "risk_segment", "updated_at"], customer_rows)

# 2–4. contracts, installments, payments
contracts, installments, payments = [], [], []
pay_seq = 1
for k in range(1, 601):
    kid = f"K{k:04d}"
    cust = random.choice(customer_ids)
    asset = random.choices(list(ASSETS), [a["weight"] for a in ASSETS.values()])[0]
    a = ASSETS[asset]
    price = round(random.uniform(*a["price"]), -5)
    dp = round(price * random.uniform(0.10, 0.25), -5)
    principal = price - dp
    rate = round(random.uniform(*a["rate"]), 3)  # flat rate per tahun
    tenor = random.choice(a["tenors"])
    start = rnd_date(dt.date(2025, 1, 1), dt.date(2026, 11, 1))
    total = principal * (1 + rate * tenor / 12)
    monthly = round(total / tenor, -3)
    branch = random.choice(CITIES)
    contracts.append([kid, cust, branch, asset, int(price), int(dp), int(principal),
                      rate, tenor, start.isoformat()])

    default_at = random.randint(1, tenor) if random.random() < 0.05 else None  # 5% macet total

    for n in range(1, tenor + 1):
        due = add_months(start, n)
        amt = monthly if n < tenor else round(total - monthly * (tenor - 1), -3)
        installments.append([kid, n, due.isoformat(), int(amt)])

        if due > AS_OF:
            continue
        if default_at and n >= default_at:
            continue

        r = random.random()
        if r < 0.72:  # tepat waktu, kadang lebih awal
            pays = [(due - dt.timedelta(days=random.randint(0, 3)), amt)]
        elif r < 0.85:  # telat
            d = due + dt.timedelta(days=random.randint(4, 45))
            if random.random() < 0.3:  # dibayar dua kali
                half = round(amt / 2, -3)
                pays = [(d, half), (d + dt.timedelta(days=random.randint(5, 20)), amt - half)]
            else:
                pays = [(d, amt)]
        elif r < 0.93:  # bayar sebagian lalu berhenti
            pays = [(due, round(amt * random.uniform(0.4, 0.8), -3))]
        else:  # tidak bayar
            pays = []

        for pd, pa in pays:
            if pd > AS_OF:
                continue
            payments.append([f"P{pay_seq:06d}", kid, n, pd.isoformat(), int(pa)])
            pay_seq += 1

write("contracts", ["contract_id", "customer_id", "branch_city", "asset_type", "price",
                    "down_payment", "principal", "flat_rate", "tenor_months", "start_date"], contracts)
write("installments", ["contract_id", "installment_no", "due_date", "amount_due"], installments)
write("payments", ["payment_id", "contract_id", "installment_no", "paid_date", "amount_paid"], payments)

print(len(contracts), "contracts,", len(installments), "installments,", len(payments), "payments")