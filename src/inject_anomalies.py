"""Inject deliberate data errors and suspicious-activity patterns.
Reads data/raw/transactions.csv (clean) and writes transactions_messy.csv.
The clean file is never modified. All data is synthetic.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 44
START = pd.Timestamp("2026-01-01")
END = pd.Timestamp("2026-06-30")

root = Path(__file__).resolve().parent.parent
raw_dir = root / "data" / "raw"
rng = np.random.default_rng(SEED)

txn = pd.read_csv(raw_dir / "transactions.csv", parse_dates=["txn_datetime"])
customers = pd.read_csv(raw_dir / "customers.csv", parse_dates=["signup_date"])
merchants = pd.read_csv(raw_dir / "merchants.csv")
n_clean = len(txn)

signup = customers.set_index("customer_id")["signup_date"]
merchant_ids = merchants["merchant_id"].values

# customers with room for activity before the end of the period
eligible = customers.loc[
    customers["signup_date"] <= pd.Timestamp("2026-05-31"), "customer_id"
].values
chosen = rng.choice(eligible, size=39, replace=False)
burst_customers = chosen[:8]
fail_customers = chosen[8:14]
large_customers = chosen[14:]


def random_start(cust):
    """A random moment after the customer signed up, in daytime hours."""
    earliest = max(signup[cust], START)
    max_days = (END - earliest).days - 1
    return earliest + pd.Timedelta(
        days=int(rng.integers(0, max_days)),
        hours=int(rng.integers(9, 20)),
        minutes=int(rng.integers(0, 60)),
    )


# ---------- Part 1: suspicious patterns (new rows) ----------
rows = []
log = []

# Pattern A: velocity burst - 12 payments within 5 minutes
for cust in burst_customers:
    start = random_start(cust)
    log.append({"pattern": "velocity_burst", "customer_id": cust, "start": start})
    for _ in range(12):
        rows.append({
            "customer_id": cust,
            "merchant_id": rng.choice(merchant_ids),
            "txn_datetime": start + pd.Timedelta(seconds=int(rng.integers(0, 300))),
            "amount_kina": round(float(rng.uniform(20, 150)), 2),
            "channel": "Mobile App",
            "status": "SUCCESS",
            "failure_reason": np.nan,
        })

# Pattern B: repeated failures - 6 failed PIN attempts in about 25 minutes
for cust in fail_customers:
    start = random_start(cust)
    merchant = rng.choice(merchant_ids)
    log.append({"pattern": "repeated_failures", "customer_id": cust, "start": start})
    for k in range(6):
        rows.append({
            "customer_id": cust,
            "merchant_id": merchant,
            "txn_datetime": start + pd.Timedelta(minutes=4 * k + int(rng.integers(0, 3))),
            "amount_kina": round(float(rng.uniform(50, 200)), 2),
            "channel": "USSD",
            "status": "FAILED",
            "failure_reason": "Wrong PIN",
        })

# Pattern C: very large single amounts
for cust in large_customers:
    start = random_start(cust)
    log.append({"pattern": "large_amount", "customer_id": cust, "start": start})
    rows.append({
        "customer_id": cust,
        "merchant_id": rng.choice(merchant_ids),
        "txn_datetime": start,
        "amount_kina": round(float(rng.uniform(5000, 15000)), 2),
        "channel": rng.choice(["QR", "Mobile App", "Agent"]),
        "status": "SUCCESS",
        "failure_reason": np.nan,
    })

suspicious = pd.DataFrame(rows)
suspicious.insert(
    0, "transaction_id",
    [f"T{n_clean + 1 + i:07d}" for i in range(len(suspicious))],
)

# ---------- Part 2: data errors (on the original rows only) ----------
all_idx = rng.permutation(n_clean)
idx_missing = all_idx[:100]
idx_negative = all_idx[100:140]
idx_channel = all_idx[140:340]
idx_orphan = all_idx[340:370]
failed_idx = txn.index[txn["status"] == "FAILED"].values
idx_noreason = rng.choice(failed_idx, size=50, replace=False)

txn.loc[idx_missing, "amount_kina"] = np.nan
txn.loc[idx_negative, "amount_kina"] = -txn.loc[idx_negative, "amount_kina"]

variants = []
for ch in txn.loc[idx_channel, "channel"]:
    variants.append(str(rng.choice([ch.lower(), ch + " ", " " + ch])))
txn.loc[idx_channel, "channel"] = variants

txn.loc[idx_orphan, "merchant_id"] = "M9999"
txn.loc[idx_noreason, "failure_reason"] = np.nan

dupes = txn.sample(150, random_state=SEED)  # exact copies, same transaction_id

# ---------- Combine and save ----------
messy = pd.concat([txn, suspicious, dupes], ignore_index=True)
messy = messy.sort_values("txn_datetime", kind="stable").reset_index(drop=True)
messy.to_csv(raw_dir / "transactions_messy.csv", index=False)
pd.DataFrame(log).to_csv(raw_dir / "injected_suspicious_log.csv", index=False)

print("clean rows:", n_clean)
print("suspicious rows added:", len(suspicious))
print("duplicate rows added:", len(dupes))
print("messy file shape:", messy.shape)
print("\nPlanted errors:")
print("  missing amounts:", len(idx_missing))
print("  negative amounts:", len(idx_negative))
print("  messy channel names:", len(idx_channel))
print("  orphan merchants:", len(idx_orphan))
print("  FAILED with no reason:", len(idx_noreason))
print("\nSuspicious patterns logged:")
print(pd.DataFrame(log)["pattern"].value_counts())