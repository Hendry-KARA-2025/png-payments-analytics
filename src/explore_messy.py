"""Inspect the messy transactions file and measure its problems."""
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parent.parent
raw_dir = root / "data" / "raw"

txn = pd.read_csv(raw_dir / "transactions_messy.csv", parse_dates=["txn_datetime"])
merchants = pd.read_csv(raw_dir / "merchants.csv")
customers = pd.read_csv(raw_dir / "customers.csv")

print("Shape:", txn.shape)

print("\nMissing values per column:")
print(txn.isna().sum())

print("\nDuplicate transaction_ids:", txn["transaction_id"].duplicated().sum())
print("Negative amounts:", (txn["amount_kina"] < 0).sum())

print("\nChannel values (as stored):")
print(txn["channel"].value_counts())

print("\nOrphan merchant rows:", (~txn["merchant_id"].isin(merchants["merchant_id"])).sum())
print("Orphan customer rows:", (~txn["customer_id"].isin(customers["customer_id"])).sum())

failed = txn[txn["status"] == "FAILED"]
print("FAILED with no reason:", failed["failure_reason"].isna().sum())

print("\nAmount summary:")
print(txn["amount_kina"].describe().round(2))