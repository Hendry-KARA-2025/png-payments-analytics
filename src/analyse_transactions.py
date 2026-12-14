"""First analysis of the cleaned transactions. All data is synthetic."""
from pathlib import Path

import pandas as pd

pd.set_option("display.width", 120)

root = Path(__file__).resolve().parent.parent
clean_dir = root / "data" / "cleaned"
raw_dir = root / "data" / "raw"

txn = pd.read_csv(clean_dir / "transactions_clean.csv", parse_dates=["txn_datetime"])
merchants = pd.read_csv(raw_dir / "merchants.csv").rename(
    columns={"region": "merchant_region"}
)

df = txn.merge(merchants, on="merchant_id", how="left")
assert len(df) == len(txn), "Join changed the row count"

df["is_success"] = df["status"] == "SUCCESS"
df["is_failed"] = df["status"] == "FAILED"
df["success_value"] = df["amount_kina"].where(df["is_success"], 0)
df["month"] = df["txn_datetime"].dt.to_period("M").astype(str)
df["hour"] = df["txn_datetime"].dt.hour


def summarise(group_col):
    """Attempts, success rate and successful payment value per group."""
    g = df.groupby(group_col).agg(
        attempts=("transaction_id", "count"),
        successes=("is_success", "sum"),
        failures=("is_failed", "sum"),
        value_kina=("success_value", "sum"),
    )
    g["success_rate_pct"] = (g["successes"] / (g["successes"] + g["failures"]) * 100).round(1)
    g["value_kina"] = g["value_kina"].round(0)
    return g


total_s, total_f = df["is_success"].sum(), df["is_failed"].sum()
print("=== OVERALL ===")
print("Attempts:", len(df))
print("Success rate %:", round(total_s / (total_s + total_f) * 100, 1))
print("Successful value (kina):", round(df["success_value"].sum()))

print("\n=== BY CHANNEL ===")
print(summarise("channel").sort_values("success_rate_pct"))

print("\n=== BY MERCHANT CATEGORY ===")
print(summarise("category").sort_values("value_kina", ascending=False))

print("\n=== BY MERCHANT REGION ===")
print(summarise("merchant_region").sort_values("attempts", ascending=False))

print("\n=== BY MONTH ===")
print(summarise("month"))

print("\n=== TOP 5 HOURS BY ATTEMPTS ===")
print(summarise("hour").sort_values("attempts", ascending=False).head(5))

print("\n=== FAILURE REASONS ===")
print(df.loc[df["is_failed"], "failure_reason"].value_counts())

by_merchant = summarise("merchant_id")
busy = by_merchant[by_merchant["attempts"] >= 150]
print("\n=== 10 LOWEST SUCCESS RATES (merchants with 150+ attempts) ===")
print(busy.sort_values("success_rate_pct").head(10))

print("\n=== TOP 5 MERCHANTS BY SUCCESSFUL VALUE ===")
print(by_merchant.sort_values("value_kina", ascending=False).head(5))