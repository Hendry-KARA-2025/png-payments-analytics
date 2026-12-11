"""Generate synthetic transactions for the PNG payments project.
All data is fake. Run generate_reference_data.py first.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 43
N_TXN = 50000
START = pd.Timestamp("2026-01-01")
END = pd.Timestamp("2026-06-30")

CHANNELS = ["QR", "Mobile App", "USSD", "Agent"]
CHANNEL_WEIGHTS = [0.35, 0.30, 0.20, 0.15]
SUCCESS_RATE = {"QR": 0.96, "Mobile App": 0.94, "USSD": 0.88, "Agent": 0.91}

FAIL_REASONS = ["Insufficient funds", "Network timeout", "Wrong PIN",
                "Limit exceeded", "Merchant unavailable"]
FAIL_WEIGHTS = [0.35, 0.25, 0.20, 0.10, 0.10]

# Typical amount (log scale) per merchant category, in kina
AMOUNT_MU = {"Retail": 3.8, "Food": 3.0, "Transport": 2.6,
             "Utilities": 4.4, "Services": 3.6}

HOUR_WEIGHTS = np.array([1, 1, 1, 1, 1, 2, 4, 7, 9, 9, 8, 8,
                         9, 8, 7, 7, 8, 9, 8, 6, 4, 3, 2, 1], dtype=float)
HOUR_WEIGHTS /= HOUR_WEIGHTS.sum()

root = Path(__file__).resolve().parent.parent
raw_dir = root / "data" / "raw"

rng = np.random.default_rng(SEED)
customers = pd.read_csv(raw_dir / "customers.csv", parse_dates=["signup_date"])
merchants = pd.read_csv(raw_dir / "merchants.csv")

# --- who pays whom (some customers and merchants are much busier) ---
cust_w = rng.lognormal(0, 1, len(customers))
cust_w /= cust_w.sum()
merch_w = rng.lognormal(0, 1, len(merchants))
merch_w /= merch_w.sum()
cust_idx = rng.choice(len(customers), size=N_TXN, p=cust_w)
merch_idx = rng.choice(len(merchants), size=N_TXN, p=merch_w)

customer_id = customers["customer_id"].values[cust_idx]
merchant_id = merchants["merchant_id"].values[merch_idx]
category = merchants["category"].values[merch_idx]

# --- when (never before the customer signed up) ---
earliest = np.maximum(customers["signup_date"].values[cust_idx], START.to_datetime64())
span_days = ((END.to_datetime64() - earliest) / np.timedelta64(1, "D")).astype(int) + 1
day_offset = (rng.random(N_TXN) * span_days).astype(int)
hours = rng.choice(24, size=N_TXN, p=HOUR_WEIGHTS)
seconds = rng.integers(0, 3600, N_TXN)
txn_datetime = (pd.to_datetime(earliest)
                + pd.to_timedelta(day_offset, unit="D")
                + pd.to_timedelta(hours, unit="h")
                + pd.to_timedelta(seconds, unit="s"))

# --- how much ---
mu = pd.Series(category).map(AMOUNT_MU).values
amount = np.exp(rng.normal(mu, 0.8)).clip(2, 3000).round(2)

# --- which channel, and did it work ---
channel = rng.choice(CHANNELS, size=N_TXN, p=CHANNEL_WEIGHTS)
base_success = pd.Series(channel).map(SUCCESS_RATE).values
problem_merchants = rng.choice(merchants["merchant_id"].values, size=10, replace=False)
penalty = np.where(pd.Series(merchant_id).isin(problem_merchants), 0.12, 0.0)
p_success = base_success - penalty

is_success = rng.random(N_TXN) < p_success
is_pending = rng.random(N_TXN) < 0.15
status = np.where(is_success, "SUCCESS", np.where(is_pending, "PENDING", "FAILED"))
reasons = rng.choice(FAIL_REASONS, size=N_TXN, p=FAIL_WEIGHTS)
failure_reason = np.where(status == "FAILED", reasons, None)

txn = pd.DataFrame({
    "customer_id": customer_id,
    "merchant_id": merchant_id,
    "txn_datetime": txn_datetime,
    "amount_kina": amount,
    "channel": channel,
    "status": status,
    "failure_reason": failure_reason,
})
txn = txn.sort_values("txn_datetime").reset_index(drop=True)
txn.insert(0, "transaction_id", [f"T{i:07d}" for i in range(1, len(txn) + 1)])

txn.to_csv(raw_dir / "transactions.csv", index=False)

# --- quick self-checks ---
print("transactions:", txn.shape)
print(txn.head())
print("\nSuccess rate by channel:")
print(txn.groupby("channel")["status"].apply(lambda s: (s == "SUCCESS").mean()).round(3))
print("\nStatus share:")
print(txn["status"].value_counts(normalize=True).round(3))
print("\nDate range:", txn["txn_datetime"].min(), "to", txn["txn_datetime"].max())
check = txn.merge(customers[["customer_id", "signup_date"]], on="customer_id")
print("Transactions before signup:",
      (check["txn_datetime"].dt.normalize() < check["signup_date"]).sum())