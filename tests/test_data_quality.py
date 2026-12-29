"""Data quality tests for the cleaned synthetic payments data.
Run the pipeline scripts first (generate, inject, clean), then: python -m pytest -v
"""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "cleaned" / "transactions_clean.csv"
RAW = ROOT / "data" / "raw"

pytestmark = pytest.mark.skipif(
    not CLEAN.exists(), reason="cleaned data not found - run the pipeline scripts first"
)


@pytest.fixture(scope="module")
def txn():
    return pd.read_csv(CLEAN, parse_dates=["txn_datetime"])


@pytest.fixture(scope="module")
def customers():
    return pd.read_csv(RAW / "customers.csv", parse_dates=["signup_date"])


@pytest.fixture(scope="module")
def merchants():
    return pd.read_csv(RAW / "merchants.csv")


def test_transaction_ids_are_unique(txn):
    assert txn["transaction_id"].is_unique


def test_no_missing_or_non_positive_amounts(txn):
    assert txn["amount_kina"].notna().all()
    assert (txn["amount_kina"] > 0).all()


def test_channels_are_standardised(txn):
    assert set(txn["channel"].unique()) == {"QR", "Mobile App", "USSD", "Agent"}


def test_statuses_are_allowed(txn):
    assert set(txn["status"].unique()) <= {"SUCCESS", "FAILED", "PENDING"}


def test_failed_rows_always_have_a_reason(txn):
    failed = txn[txn["status"] == "FAILED"]
    assert failed["failure_reason"].notna().all()


def test_only_failed_rows_have_a_reason(txn):
    not_failed = txn[txn["status"] != "FAILED"]
    assert not_failed["failure_reason"].isna().all()


def test_every_merchant_exists(txn, merchants):
    assert txn["merchant_id"].isin(merchants["merchant_id"]).all()


def test_every_customer_exists(txn, customers):
    assert txn["customer_id"].isin(customers["customer_id"]).all()


def test_no_payment_before_customer_signup(txn, customers):
    merged = txn.merge(customers[["customer_id", "signup_date"]], on="customer_id")
    assert (merged["txn_datetime"].dt.normalize() >= merged["signup_date"]).all()


def test_dates_are_inside_the_study_period(txn):
    assert txn["txn_datetime"].min() >= pd.Timestamp("2026-01-01")
    assert txn["txn_datetime"].max() < pd.Timestamp("2026-07-01")


def test_expected_row_count(txn):
    # 50,307 raw rows minus 320 rejected = 49,987 (fixed by the random seeds)
    assert len(txn) == 49987