import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_data
from utils.helper import sidebar_filters, show_empty_state, format_currency
from utils.style import inject_css
from utils.config import DISCOUNT_BINS, DISCOUNT_LABELS

st.set_page_config(page_title="Discount Analysis", page_icon="💸", layout="wide")
inject_css()

st.title("💸 Discount Impact Analysis")
st.caption("How discounting strategy affects profitability across customer segments.")

df = load_data()
df = sidebar_filters(df)

if df.empty:
    show_empty_state()

correlation = df["Order Item Discount Rate"].corr(df["Order Profit Per Order"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Avg Discount Rate", f"{df['Order Item Discount Rate'].mean() * 100:.1f}%")
c2.metric("Avg Profit / Order", format_currency(df["Order Profit Per Order"].mean()))
c3.metric("Correlation (Discount vs Profit)", f"{correlation:.2f}")
c4.metric("Total Discount Given", format_currency(df["Order Item Discount"].sum()))

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🎯 Discount vs Profit", "📊 Buckets & Segments", "🔗 Correlation"])

with tab1:
    min_disc, max_disc = float(df["Order Item Discount Rate"].min()), float(df["Order Item Discount Rate"].max())
    disc_range = st.slider(
        "Filter by Discount Rate range", min_disc, max_disc, (min_disc, max_disc), step=0.01,
        format="%.2f", key="disc_range",
    )

    segments_available = sorted(df["Customer Segment"].dropna().unique().tolist())
    selected_segments = st.multiselect(
        "Customer Segment(s)", segments_available, default=segments_available, key="disc_segments"
    )

    range_df = df[
        (df["Order Item Discount Rate"] >= disc_range[0])
        & (df["Order Item Discount Rate"] <= disc_range[1])
        & (df["Customer Segment"].isin(selected_segments))
    ]

    if range_df.empty:
        st.info("No orders match this discount range / segment selection.")
    else:
        sample_df = range_df.sample(min(5000, len(range_df)), random_state=42)
        fig = px.scatter(
            sample_df, x="Order Item Discount Rate", y="Order Profit Per Order",
            color="Customer Segment", title="Discount Rate vs Profit (sample of orders)",
            opacity=0.6,
        )
        fig.update_xaxes(tickformat=".0%")
        st.plotly_chart(fig, width="stretch")

        discount_profit = (
            range_df.groupby("Order Item Discount Rate")["Order Profit Per Order"]
            .mean().reset_index().sort_values("Order Item Discount Rate")
        )
        fig2 = px.line(
            discount_profit, x="Order Item Discount Rate", y="Order Profit Per Order",
            title="Avg Profit Trend Across Discount Rates", markers=True,
        )
        fig2.update_xaxes(tickformat=".0%")
        st.plotly_chart(fig2, width="stretch")

with tab2:
    bins = DISCOUNT_BINS
    labels = DISCOUNT_LABELS
    df["Discount Bucket"] = pd.cut(df["Order Item Discount Rate"], bins=bins, labels=labels)

    col_a, col_b = st.columns(2)
    with col_a:
        bucket_summary = (
            df.groupby("Discount Bucket")
            .agg({"Order Profit Per Order": "mean", "Sales": "sum"})
            .reset_index()
        )
        fig3 = px.bar(
            bucket_summary, x="Discount Bucket", y="Order Profit Per Order", color="Sales",
            title="Avg Profit by Discount Bucket", text_auto=".2f",
        )
        st.plotly_chart(fig3, width="stretch")

    with col_b:
        seg_discount = (
            df.groupby("Customer Segment")
            .agg({"Order Item Discount Rate": "mean", "Order Profit Per Order": "mean", "Sales": "sum"})
            .reset_index()
        )
        fig4 = px.bar(
            seg_discount, x="Customer Segment", y="Order Item Discount Rate",
            color="Order Profit Per Order", title="Avg Discount Rate by Customer Segment",
            text_auto=".1%",
        )
        fig4.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig4, width="stretch")

    st.subheader("Bucket Breakdown")
    st.dataframe(
        bucket_summary.style.format({"Order Profit Per Order": "${:,.2f}", "Sales": "${:,.2f}"}),
        width="stretch",
    )

with tab3:
    corr_cols = [c for c in ["Order Item Discount Rate", "Order Profit Per Order", "Sales", "Profit Margin %"] if c in df.columns]
    st.dataframe(
        df[corr_cols].corr().style.format("{:.2f}").background_gradient(cmap="RdYlGn", vmin=-1, vmax=1),
        width="stretch",
    )

    if correlation < -0.1:
        st.warning(f"⚠️ Higher discounts tend to **reduce profit** (correlation: {correlation:.2f}). Consider reviewing discount thresholds for low-margin products.")
    elif correlation > 0.1:
        st.success(f"✅ Discounts show a **positive association** with profit (correlation: {correlation:.2f}).")
    else:
        st.info(f"ℹ️ Discount rate has a weak relationship with profit (correlation: {correlation:.2f}).")