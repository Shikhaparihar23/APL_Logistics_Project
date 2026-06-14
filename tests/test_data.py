"""
Basic unit tests for the APL Logistics Dashboard.

Run with: pytest tests/
"""

import sys
import os
import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_loader import load_data
from utils.config import REQUIRED_COLUMNS, TIER_LABELS, DISCOUNT_BINS, DISCOUNT_LABELS


@pytest.fixture(scope="module")
def df():
    return load_data.__wrapped__() if hasattr(load_data, "__wrapped__") else load_data()


def test_load_data_returns_dataframe(df):
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0


def test_required_columns_present(df):
    for col in REQUIRED_COLUMNS:
        assert col in df.columns, f"Missing required column: {col}"


def test_no_nulls_in_critical_columns(df):
    for col in ["Customer Id", "Sales", "Order Profit Per Order"]:
        assert df[col].isna().sum() == 0


def test_derived_columns_exist(df):
    assert "Profit Margin %" in df.columns
    assert "Shipping Delay" in df.columns


def test_qcut_tiers_valid(df):
    customer_profit = (
        df.groupby("Customer Id")["Order Profit Per Order"].sum().reset_index()
    )
    tiers = pd.qcut(
        customer_profit["Order Profit Per Order"],
        q=3, labels=TIER_LABELS, duplicates="drop",
    )
    assert set(tiers.cat.categories).issubset(set(TIER_LABELS))


def test_discount_buckets_cover_range(df):
    buckets = pd.cut(df["Order Item Discount Rate"], bins=DISCOUNT_BINS, labels=DISCOUNT_LABELS)
    assert buckets.notna().all()


def test_sales_and_profit_are_numeric(df):
    assert pd.api.types.is_numeric_dtype(df["Sales"])
    assert pd.api.types.is_numeric_dtype(df["Order Profit Per Order"])