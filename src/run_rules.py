"""Create the suspicious_flags view and test it against the planted answer key."""
import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")
view_sql = (root / "sql" / "03_suspicious_rules.sql").read_text(encoding="utf-8")
log = pd.read_csv(root / "data" / "raw" / "injected_suspicious_log.csv")

PATTERN_TO_RULE = {
    "velocity_burst": "VELOCITY",
    "repeated_failures": "REPEATED_FAILURES",
    "large_amount": "LARGE_AMOUNT",
}

with psycopg.connect(
    host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
    dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"], connect_timeout=10,
) as conn:
    conn.execute(view_sql)
    cur = conn.execute("SELECT rule, customer_id, transaction_id FROM suspicious_flags")
    flags = pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])

print("Flagged by rule:")
print(flags.groupby("rule").agg(
    transactions=("transaction_id", "count"),
    customers=("customer_id", "nunique"),
).to_string())

print("\nCheck against the planted answer key:")
for pattern, rule in PATTERN_TO_RULE.items():
    planted = set(log.loc[log["pattern"] == pattern, "customer_id"])
    flagged = set(flags.loc[flags["rule"] == rule, "customer_id"])
    print(f"  {rule}: planted {len(planted)}, caught {len(planted & flagged)}, "
          f"extra customers flagged {len(flagged - planted)}")