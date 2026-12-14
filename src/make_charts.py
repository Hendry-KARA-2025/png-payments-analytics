"""Save four charts from the cleaned transactions. All data is synthetic."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save to files, no pop-up windows
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parent.parent
clean_dir = root / "data" / "cleaned"
raw_dir = root / "data" / "raw"
chart_dir = root / "outputs" / "charts"
chart_dir.mkdir(parents=True, exist_ok=True)

txn = pd.read_csv(clean_dir / "transactions_clean.csv", parse_dates=["txn_datetime"])
merchants = pd.read_csv(raw_dir / "merchants.csv")
df = txn.merge(merchants[["merchant_id", "category"]], on="merchant_id", how="left")

df["is_success"] = df["status"] == "SUCCESS"
df["is_failed"] = df["status"] == "FAILED"
df["success_value"] = df["amount_kina"].where(df["is_success"], 0)
df["month"] = df["txn_datetime"].dt.to_period("M").astype(str)


def success_rate(col):
    """Success rate % = SUCCESS / (SUCCESS + FAILED). PENDING is excluded."""
    g = df.groupby(col).agg(s=("is_success", "sum"), f=("is_failed", "sum"))
    return (g["s"] / (g["s"] + g["f"]) * 100).round(1)


def save(fig, name):
    fig.savefig(chart_dir / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


overall = df["is_success"].sum() / (df["is_success"].sum() + df["is_failed"].sum()) * 100

# Chart 1: success rate by channel
rates = success_rate("channel").sort_values()
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.barh(rates.index, rates.values, color="#2a6f97")
ax.bar_label(bars, fmt="%.1f%%", padding=3)
ax.set_xlim(80, 100)
ax.set_xlabel("Success rate (%)  [axis starts at 80%]")
ax.set_title("Payment success rate by channel (synthetic data)")
save(fig, "01_success_rate_by_channel.png")

# Chart 2: monthly attempts and success rate
monthly = df.groupby("month").size()
monthly_rate = success_rate("month")
fig, ax1 = plt.subplots(figsize=(8, 4))
ax1.bar(monthly.index, monthly.values, color="#a9d6e5")
ax1.set_ylabel("Transaction attempts")
ax2 = ax1.twinx()
ax2.plot(monthly_rate.index, monthly_rate.values, color="#c1121f", marker="o")
ax2.set_ylim(0, 100)
ax2.set_ylabel("Success rate (%)")
ax1.set_title("Monthly volume and success rate (synthetic data)")
save(fig, "02_monthly_volume_and_success_rate.png")

# Chart 3: successful payment value by merchant category
value = (df.groupby("category")["success_value"].sum() / 1000).sort_values()
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.barh(value.index, value.values, color="#52796f")
ax.bar_label(bars, fmt="K%.0fk", padding=3)
ax.set_xlabel("Successful payment value (thousand kina)")
ax.set_title("Value by merchant category (synthetic data)")
save(fig, "03_value_by_category.png")

# Chart 4: lowest success-rate merchants (150+ attempts)
attempts = df.groupby("merchant_id").size()
by_merchant = success_rate("merchant_id")[attempts >= 150].sort_values().head(10)
fig, ax = plt.subplots(figsize=(8, 4.5))
bars = ax.barh(by_merchant.index[::-1], by_merchant.values[::-1], color="#bc4749")
ax.bar_label(bars, fmt="%.1f%%", padding=3)
ax.axvline(overall, color="black", linestyle="--", label=f"Overall {overall:.1f}%")
ax.set_xlim(80, 100)
ax.set_xlabel("Success rate (%)  [axis starts at 80%]")
ax.set_title("10 lowest success rates, merchants with 150+ attempts (synthetic data)")
ax.legend(loc="lower right")
save(fig, "04_lowest_merchant_success_rates.png")