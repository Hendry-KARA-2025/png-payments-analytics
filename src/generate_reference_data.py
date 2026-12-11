"""Generate synthetic customers and merchants for the PNG payments project.
All data is fake. Not connected to any real person, business or institution.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_CUSTOMERS = 2000
N_MERCHANTS = 150

REGIONS = ["NCD", "Morobe", "Western Highlands", "Eastern Highlands",
           "East New Britain", "Madang", "Central", "Milne Bay",
           "Southern Highlands", "Western"]
REGION_WEIGHTS = [0.30, 0.14, 0.12, 0.10, 0.07, 0.07, 0.06, 0.05, 0.05, 0.04]

CATEGORIES = ["Retail", "Food", "Transport", "Utilities", "Services"]
CATEGORY_WEIGHTS = [0.35, 0.30, 0.15, 0.08, 0.12]

PREFIXES = ["Highland", "Coastal", "Island", "Lagoon", "Valley",
            "Sunrise", "Pacific", "River", "Mountain", "Harbour"]
SUFFIXES = {
    "Retail": ["Trade Store", "General Store", "Hardware", "Clothing"],
    "Food": ["Fresh Market", "Bakery", "Kai Bar", "Takeaway"],
    "Transport": ["PMV Service", "Taxi", "Ferry", "Fuel Stop"],
    "Utilities": ["Power Payments", "Water Payments", "Airtime Shop"],
    "Services": ["Salon", "Laundry", "Repairs", "Printing"],
}

root = Path(__file__).resolve().parent.parent
raw_dir = root / "data" / "raw"
raw_dir.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(SEED)

# --- customers ---
start = pd.Timestamp("2023-01-01")
span_days = (pd.Timestamp("2026-06-30") - start).days + 1
customers = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(1, N_CUSTOMERS + 1)],
    "region": rng.choice(REGIONS, size=N_CUSTOMERS, p=REGION_WEIGHTS),
    "signup_date": start + pd.to_timedelta(rng.integers(0, span_days, N_CUSTOMERS), unit="D"),
    "kyc_level": rng.choice([1, 2, 3], size=N_CUSTOMERS, p=[0.50, 0.35, 0.15]),
})
customers["signup_date"] = customers["signup_date"].dt.date

# --- merchants ---
categories = rng.choice(CATEGORIES, size=N_MERCHANTS, p=CATEGORY_WEIGHTS)
names = [f"{rng.choice(PREFIXES)} {rng.choice(SUFFIXES[c])}" for c in categories]
merchants = pd.DataFrame({
    "merchant_id": [f"M{i:04d}" for i in range(1, N_MERCHANTS + 1)],
    "merchant_name": names,
    "category": categories,
    "region": rng.choice(REGIONS, size=N_MERCHANTS, p=REGION_WEIGHTS),
})

customers.to_csv(raw_dir / "customers.csv", index=False)
merchants.to_csv(raw_dir / "merchants.csv", index=False)

print("customers:", customers.shape)
print(customers.head())
print("merchants:", merchants.shape)
print(merchants.head())