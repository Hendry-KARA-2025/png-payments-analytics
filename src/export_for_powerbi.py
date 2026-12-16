"""Export enriched transactions and suspicious flags for the Power BI dashboard."""
import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")
out_dir = root / "dashboard" / "data"
out_dir.mkdir(parents=True, exist_ok=True)

QUERIES = {
    "transactions_enriched": """
        SELECT t.transaction_id, t.txn_datetime, t.txn_datetime::date AS txn_date,
               EXTRACT(HOUR FROM t.txn_datetime)::int AS txn_hour,
               t.amount_kina, t.channel, t.status, t.failure_reason,
               t.merchant_id, m.merchant_name, m.category,
               m.region AS merchant_region,
               t.customer_id, c.region AS customer_region, c.kyc_level
        FROM transactions t
        JOIN merchants m ON m.merchant_id = t.merchant_id
        JOIN customers c ON c.customer_id = t.customer_id
        ORDER BY t.txn_datetime""",
    "suspicious_flags": """
        SELECT transaction_id, customer_id, txn_datetime, rule
        FROM suspicious_flags
        ORDER BY txn_datetime""",
}

with psycopg.connect(
    host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
    dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"], connect_timeout=10,
) as conn:
    for name, query in QUERIES.items():
        cur = conn.execute(query)
        df = pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])
        df.to_csv(out_dir / f"{name}.csv", index=False)
        print(f"{name}.csv: {len(df)} rows")