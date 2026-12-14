"""Clean the messy transactions file.
Raw data is never modified. Outputs go to data/cleaned and docs.
"""
from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parent.parent
raw_dir = root / "data" / "raw"
clean_dir = root / "data" / "cleaned"
docs_dir = root / "docs"
clean_dir.mkdir(parents=True, exist_ok=True)

txn = pd.read_csv(raw_dir / "transactions_messy.csv", parse_dates=["txn_datetime"])
merchants = pd.read_csv(raw_dir / "merchants.csv")
customers = pd.read_csv(raw_dir / "customers.csv")

start_rows = len(txn)
report = []    # (issue, rows affected, action)
rejected = []  # rows removed, kept for traceability


def reject(df, mask, reason):
    """Move rows matching mask to the rejected list and return the rest."""
    bad = df[mask].copy()
    bad["reject_reason"] = reason
    rejected.append(bad)
    report.append((reason, len(bad), "Rejected"))
    return df[~mask].copy()


# 1. Remove rows that cannot be trusted
txn = reject(txn, txn["transaction_id"].duplicated(keep="first"), "Duplicate transaction_id")
txn = reject(txn, txn["amount_kina"].isna(), "Missing amount")
txn = reject(txn, txn["amount_kina"] < 0, "Negative amount")
txn = reject(txn, ~txn["merchant_id"].isin(merchants["merchant_id"]), "Unknown merchant_id")
txn = reject(txn, ~txn["customer_id"].isin(customers["customer_id"]), "Unknown customer_id")

# 2. Fix values that can be repaired
channel_map = {"qr": "QR", "mobile app": "Mobile App", "ussd": "USSD", "agent": "Agent"}
original_channel = txn["channel"].copy()
txn["channel"] = txn["channel"].str.strip().str.lower().map(channel_map)
assert txn["channel"].notna().all(), "Unexpected channel value found"
report.append(("Messy channel names", int((original_channel != txn["channel"]).sum()), "Standardised"))

no_reason = (txn["status"] == "FAILED") & txn["failure_reason"].isna()
txn.loc[no_reason, "failure_reason"] = "Unknown"
report.append(("FAILED with no reason", int(no_reason.sum()), "Filled with 'Unknown'"))

# 3. Save outputs
txn = txn.sort_values("txn_datetime").reset_index(drop=True)
txn.to_csv(clean_dir / "transactions_clean.csv", index=False)
pd.concat(rejected).to_csv(clean_dir / "rejected_rows.csv", index=False)

lines = [
    "# Data Quality Report",
    "",
    "Synthetic data. Produced by src/clean_transactions.py.",
    "",
    f"- Rows in raw file: {start_rows}",
    f"- Rows in cleaned file: {len(txn)}",
    f"- Rows rejected: {start_rows - len(txn)}",
    "",
    "| Issue | Rows | Action |",
    "|---|---|---|",
]
lines += [f"| {issue} | {n} | {action} |" for issue, n, action in report]
(docs_dir / "data_quality_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

# 4. Self-checks
print("raw rows:", start_rows)
print("clean rows:", len(txn))
for issue, n, action in report:
    print(f"  {issue}: {n} ({action})")
print("\nDuplicate IDs left:", txn["transaction_id"].duplicated().sum())
print("Missing amounts left:", txn["amount_kina"].isna().sum())
print("Negative amounts left:", (txn["amount_kina"] < 0).sum())
print("Channels:", sorted(txn["channel"].unique()))