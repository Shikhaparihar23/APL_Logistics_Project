import streamlit as st
import pandas as pd

from utils.config import DATA_PATH, CSV_ENCODING, REQUIRED_COLUMNS


class DataValidationError(Exception):
    """Raised when the loaded dataset is missing required columns."""


@st.cache_data(show_spinner="Loading logistics data...")
def load_data() -> pd.DataFrame:
    """
    Load the APL Logistics dataset, validate it, clean it, and add
    useful derived columns. Cached so the CSV is read only once per session.
    """
    try:
        df = pd.read_csv(DATA_PATH, encoding=CSV_ENCODING)
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"Could not find data file at '{DATA_PATH}'. "
            "Make sure APL_Logistics.csv is placed inside the 'data/' folder."
        ) from exc

    # Drop fully empty / unnamed columns if present
    df = df.loc[:, ~df.columns.str.contains("^Unnamed")]
    df.columns = df.columns.str.strip()

    # --- Validate required columns ---
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(
            f"Dataset is missing required columns: {missing}"
        )

    # Drop rows missing critical fields
    df = df.dropna(subset=["Customer Id", "Sales", "Order Profit Per Order"])

    # Ensure correct dtypes
    numeric_cols = [
        "Sales",
        "Order Profit Per Order",
        "Order Item Discount",
        "Order Item Discount Rate",
        "Order Item Product Price",
        "Order Item Profit Ratio",
        "Order Item Quantity",
        "Order Item Total",
        "Product Price",
        "Benefit per order",
        "Sales per customer",
        "Days for shipping (real)",
        "Days for shipment (scheduled)",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # --- Derived columns ---
    if "Days for shipping (real)" in df.columns and "Days for shipment (scheduled)" in df.columns:
        df["Shipping Delay"] = (
            df["Days for shipping (real)"] - df["Days for shipment (scheduled)"]
        )

    if "Customer Fname" in df.columns and "Customer Lname" in df.columns:
        df["Customer Name"] = (
            df["Customer Fname"].fillna("").astype(str) + " "
            + df["Customer Lname"].fillna("").astype(str)
        ).str.strip()

    df["Profit Margin %"] = (
        df["Order Profit Per Order"] / df["Sales"].replace(0, pd.NA)
    ) * 100

    return df


@st.cache_data(show_spinner=False)
def get_filter_options(df: pd.DataFrame) -> dict:
    """Pre-compute sorted unique values for filter dropdowns (cached)."""
    return {
        "markets": sorted(df["Market"].dropna().unique().tolist()),
        "regions": sorted(df["Order Region"].dropna().unique().tolist()),
        "segments": sorted(df["Customer Segment"].dropna().unique().tolist()),
        "categories": sorted(df["Category Name"].dropna().unique().tolist()),
        "shipping_modes": sorted(df["Shipping Mode"].dropna().unique().tolist()),
    }