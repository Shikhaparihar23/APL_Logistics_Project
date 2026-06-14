import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_data
from utils.helper import sidebar_filters, show_empty_state, format_currency
from utils.style import inject_css
from utils.config import TIER_LABELS, TIER_COLORS

st.set_page_config(page_title="Customer Analysis", page_icon="👥", layout="wide")
inject_css()

st.title("👥 Customer Analysis")
st.caption("Customer-level profitability, segmentation, and top performers.")

df = load_data()
df = sidebar_filters(df)

if df.empty:
    show_empty_state()

agg_dict = {"Sales": "sum", "Order Profit Per Order": "sum", "Order Item Quantity": "sum"}
if "Customer Name" in df.columns:
    agg_dict["Customer Name"] = "first"

customer_profit = df.groupby("Customer Id").agg(agg_dict).reset_index()

try:
    customer_profit["Tier"] = pd.qcut(
        customer_profit["Order Profit Per Order"], q=3,
        labels=TIER_LABELS, duplicates="drop",
    )
except ValueError:
    customer_profit["Tier"] = "Silver"

label_col = "Customer Name" if "Customer Name" in customer_profit.columns else "Customer Id"
tier_colors = TIER_COLORS

# --- KPIs ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Customers", f"{customer_profit['Customer Id'].nunique():,}")
c2.metric("Avg Revenue / Customer", format_currency(customer_profit["Sales"].mean()))
c3.metric("Avg Profit / Customer", format_currency(customer_profit["Order Profit Per Order"].mean()))
c4.metric("Top Customer Profit", format_currency(customer_profit["Order Profit Per Order"].max()))

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🏆 Top Customers", "🥧 Segmentation", "📋 Explorer"])

with tab1:
    top_n = st.slider("Number of top customers to show", 5, 30, 10, key="top_n_customers")

    top_n_df = customer_profit.nlargest(top_n, "Order Profit Per Order")

    fig1 = px.bar(
        top_n_df, x=label_col, y="Order Profit Per Order", color="Tier",
        title=f"Top {top_n} Customers by Profit", text_auto=".2s",
        color_discrete_map=tier_colors,
    )
    fig1.update_xaxes(type="category", title="Customer")
    fig1.update_layout(xaxis_tickangle=-30)
    st.plotly_chart(fig1, width="stretch")

    fig3 = px.scatter(
        customer_profit, x="Sales", y="Order Profit Per Order", color="Tier",
        size="Order Item Quantity", hover_name=label_col,
        title="Revenue vs Profit by Customer", color_discrete_map=tier_colors,
    )
    st.plotly_chart(fig3, width="stretch")

with tab2:
    selected_tiers = st.multiselect(
        "Filter by Tier", options=TIER_LABELS,
        default=TIER_LABELS, key="tier_filter",
    )
    tier_df = customer_profit[customer_profit["Tier"].isin(selected_tiers)]

    col_a, col_b = st.columns(2)
    with col_a:
        tier_count = tier_df["Tier"].value_counts().reset_index()
        tier_count.columns = ["Tier", "Count"]
        fig2 = px.pie(
            tier_count, names="Tier", values="Count",
            title="Customer Segmentation by Tier", hole=0.45,
            color="Tier", color_discrete_map=tier_colors,
        )
        st.plotly_chart(fig2, width="stretch")

    with col_b:
        seg_summary = (
            df.groupby("Customer Segment")
            .agg({"Sales": "sum", "Order Profit Per Order": "sum", "Customer Id": "nunique"})
            .reset_index().rename(columns={"Customer Id": "Customers"})
        )
        fig4 = px.bar(
            seg_summary, x="Customer Segment", y=["Sales", "Order Profit Per Order"],
            barmode="group", title="Sales & Profit by Customer Segment",
        )
        st.plotly_chart(fig4, width="stretch")

with tab3:
    search = st.text_input("🔍 Search by Customer ID or Name", "")
    sort_by = st.selectbox(
        "Sort by", ["Order Profit Per Order", "Sales", "Order Item Quantity"], index=0
    )

    explore_df = customer_profit.copy()
    if search:
        mask = explore_df["Customer Id"].astype(str).str.contains(search, case=False, na=False)
        if label_col in explore_df.columns:
            mask = mask | explore_df[label_col].astype(str).str.contains(search, case=False, na=False)
        explore_df = explore_df[mask]

    display_cols = [c for c in [label_col, "Sales", "Order Profit Per Order", "Order Item Quantity", "Tier"]
                     if c in explore_df.columns]

    st.dataframe(
        explore_df.sort_values(sort_by, ascending=False)[display_cols]
        .style.format({"Sales": "${:,.2f}", "Order Profit Per Order": "${:,.2f}"}),
        width="stretch", height=420,
    )
