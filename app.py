import streamlit as st
import pandas as pd
from utils.data_loader import load_data
from utils.helper import sidebar_filters, show_empty_state, format_currency
from utils.style import inject_css, nav_card

st.set_page_config(
    page_title="APL Logistics Dashboard",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

st.title("🚚 APL Logistics Analytics Dashboard")
st.caption("End-to-end view of sales, profitability, customers, and regional performance.")

df = load_data()
df = sidebar_filters(df)

if df.empty:
    show_empty_state()

st.markdown("### 📊 Key Performance Indicators")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Orders", f"{len(df):,}")
c2.metric("Total Sales", format_currency(df["Sales"].sum()))
c3.metric("Total Profit", format_currency(df["Order Profit Per Order"].sum()))
c4.metric("Unique Customers", f"{df['Customer Id'].nunique():,}")

overall_margin = (
    df["Order Profit Per Order"].sum() / df["Sales"].sum() * 100
    if df["Sales"].sum() else 0
)
c5.metric("Overall Margin", f"{overall_margin:.1f}%")

st.markdown("---")
st.markdown("### 🧭 Explore the Dashboard")

nav1, nav2, nav3, nav4, nav5 = st.columns(5)
with nav1:
    nav_card("👥", "Customer Analysis", "Segmentation, tiers & top customers")
    st.page_link("pages/1_Customer_Analysis.py", label="Open →", icon="👥")
with nav2:
    nav_card("📦", "Product Analysis", "Category & product profitability")
    st.page_link("pages/2_Product_Analysis.py", label="Open →", icon="📦")
with nav3:
    nav_card("💸", "Discount Analysis", "Discount impact on margins")
    st.page_link("pages/3_Discount_Analysis.py", label="Open →", icon="💸")
with nav4:
    nav_card("🌍", "Market Analysis", "Regional performance & shipping")
    st.page_link("pages/4_Market_Analysis.py", label="Open →", icon="🌍")
with nav5:
    nav_card("🧪", "What-If Simulator", "Model discount impact on profit")
    st.page_link("pages/5_Whatif_Simulator.py", label="Open →", icon="🧪")

st.markdown("---")

tab1, tab2 = st.tabs(["🔍 Data Preview", "ℹ️ Column Info"])

with tab1:
    n_rows = st.slider("Rows to preview", 5, 200, 50, step=5)
    search = st.text_input("Search Customer Name / Product Name", "")

    preview = df.copy()
    if search:
        mask = False
        for col in ["Customer Name", "Product Name"]:
            if col in preview.columns:
                mask = mask | preview[col].astype(str).str.contains(search, case=False, na=False)
        preview = preview[mask]

    st.dataframe(preview.head(n_rows), width="stretch")

with tab2:
    info = pd.DataFrame({
        "Column": df.columns,
        "Type": df.dtypes.astype(str),
        "Non-Null": df.notna().sum().values,
    })
    st.dataframe(info, width="stretch")