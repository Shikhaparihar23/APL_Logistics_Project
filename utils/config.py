"""Centralized configuration and constants for the APL Logistics Dashboard."""

import os

# --- Paths ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "APL_Logistics.csv")
CSV_ENCODING = "latin-1"

# --- Tier configuration ---
TIER_LABELS = ["Silver", "Gold", "Platinum"]
TIER_COLORS = {"Silver": "#B0B7C3", "Gold": "#F5B70F", "Platinum": "#6C5CE7"}

# --- Discount buckets ---
DISCOUNT_BINS = [-0.01, 0.05, 0.10, 0.15, 0.20, 1.0]
DISCOUNT_LABELS = ["0-5%", "5-10%", "10-15%", "15-20%", "20%+"]

# --- Required columns (used for validation) ---
REQUIRED_COLUMNS = [
    "Customer Id",
    "Sales",
    "Order Profit Per Order",
    "Order Item Discount Rate",
    "Order Item Discount",
    "Order Item Quantity",
    "Market",
    "Order Region",
    "Customer Segment",
    "Category Name",
    "Product Name",
    "Shipping Mode",
    "Late_delivery_risk",
]

# --- App metadata ---
APP_TITLE = "APL Logistics Analytics Dashboard"
APP_ICON = "🚚"