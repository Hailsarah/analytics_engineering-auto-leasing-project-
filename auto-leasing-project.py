import sys
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner

PROJECT_DIR = Path(__file__).parent
DB_PATH = PROJECT_DIR / 'leasing.duckdb'
AS_OF_DATE = '2026-12-01'

dbt = dbtRunner()
common = ['--project-dir', str(PROJECT_DIR), '--profiles-dir', str(PROJECT_DIR)]

# Load seeds/*.csv, build the models, then run the data tests
for command in (
    ['seed'],
    ['run', '--vars', f'{{as_of_date: {AS_OF_DATE}}}'],
    ['test'],
):
    result = dbt.invoke(command + common)
    if not result.success:
        sys.exit(f"dbt {command[0]} failed: {result.exception}")

conn = duckdb.connect(str(DB_PATH))

payment_count = conn.execute("select count(*) from payments").fetchone()[0]
print('Payments:', payment_count)

contracts, installments, total = conn.execute(
    "select count(distinct contract_key), count(*), sum(balance) "
    "from fct_installments where status = 'overdue'"
).fetchone()
print('Contracts with unpaid overdue installments:', contracts)
print('Unpaid overdue installments:', installments)
print('Unpaid overdue balance:', total)