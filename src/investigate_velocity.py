"""Look at the VELOCITY flag on a customer we did not plant."""
import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

pd.set_option("display.width", 120)

root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")
log = pd.read_csv(root / "data" / "raw" / "injected_suspicious_log.csv")
planted = set(log.loc[log["pattern"] == "velocity_burst", "customer_id"])

with psycopg.connect(
    host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
    dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"], connect_timeout=10,
) as conn:
    cur = conn.execute("SELECT DISTINCT customer_id FROM suspicious_flags WHERE rule = 'VELOCITY'")
    extra = sorted({r[0] for r in cur.fetchall()} - planted)
    print("Customers flagged but not planted:", extra)

    for cust in extra:
        total = conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE customer_id = %s", (cust,)
        ).fetchone()[0]
        print(f"\n{cust}: {total} transactions in total")
        cur = conn.execute(
            """WITH f AS (
                   SELECT MIN(txn_datetime) AS t FROM suspicious_flags
                   WHERE rule = 'VELOCITY' AND customer_id = %s)
               SELECT transaction_id, txn_datetime, amount_kina, channel, status
               FROM transactions, f
               WHERE customer_id = %s
                 AND txn_datetime BETWEEN f.t - INTERVAL '10 minutes' AND f.t
               ORDER BY txn_datetime""",
            (cust, cust),
        )
        df = pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])
        print("Payments in the 10 minutes up to the flag:")
        print(df.to_string(index=False))