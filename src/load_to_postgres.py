"""Load customers, merchants and cleaned transactions into PostgreSQL."""
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")

# Load order matters: parents first, because transactions reference them.
FILES = [
    ("customers", root / "data" / "raw" / "customers.csv"),
    ("merchants", root / "data" / "raw" / "merchants.csv"),
    ("transactions", root / "data" / "cleaned" / "transactions_clean.csv"),
]

with psycopg.connect(
    host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
    dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"], connect_timeout=10,
) as conn:
    conn.execute("TRUNCATE transactions, merchants, customers;")  # safe to rerun

    for table, path in FILES:
        with conn.cursor() as cur:
            sql = f"COPY {table} FROM STDIN WITH (FORMAT csv, HEADER true)"
            with cur.copy(sql) as copy, open(path, "rb") as f:
                while chunk := f.read(65536):
                    copy.write(chunk)

    print("Rows loaded:")
    for table, _ in FILES:
        n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {n}")

    print("\nTransactions by status:")
    for status, n in conn.execute(
        "SELECT status, COUNT(*) FROM transactions GROUP BY status ORDER BY 2 DESC"
    ):
        print(f"  {status}: {n}")