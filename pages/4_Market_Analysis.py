import streamlit as st
import plotly.express as px
from utils.data_loader import load_data
from utils.helper import sidebar_filters, show_empty_state, format_currency
from utils.style import inject_css

st.set_page_config(page_title="Market Analysis", page_icon="🌍", layout="wide")
inject_css()

st.title("🌍 Market Analysis")
st.caption("Regional sales, profitability, shipping performance, and delivery risk.")

df = load_data()
df = sidebar_filters(df)

if df.empty:
    show_empty_state()

market = (
    df.groupby("Market")
    .agg({"Sales": "sum", "Order Profit Per Order": "sum", "Customer Id": "nunique"})
    .reset_index().rename(columns={"Customer Id": "Customers"})
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Markets", df["Market"].nunique())
c2.metric("Order Regions", df["Order Region"].nunique())
c3.metric("Total Sales", format_currency(df["Sales"].sum()))
c4.metric("Total Profit", format_currency(df["Order Profit Per Order"].sum()))

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🌍 Market Overview", "🚚 Shipping & Risk", "📋 Summary Table"])

with tab1:
    market_options = sorted(market["Market"].dropna().unique().tolist())
    selected_markets = st.multiselect("Filter Markets", market_options, default=market_options, key="market_select")
    m_df = market[market["Market"].isin(selected_markets)]
    region_df = df[df["Market"].isin(selected_markets)]

    col_a, col_b = st.columns(2)
    with col_a:
        fig1 = px.bar(
            m_df.sort_values("Sales", ascending=False), x="Market", y="Sales",
            color="Order Profit Per Order", title="Revenue by Market", text_auto=".2s",
        )
        st.plotly_chart(fig1, width="stretch")
    with col_b:
        fig2 = px.bar(
            m_df.sort_values("Order Profit Per Order", ascending=False), x="Market",
            y="Order Profit Per Order", color="Customers", title="Profit by Market", text_auto=".2s",
        )
        st.plotly_chart(fig2, width="stretch")

    region = (
        region_df.groupby("Order Region")["Order Profit Per Order"]
        .sum().reset_index().sort_values("Order Profit Per Order", ascending=False)
    )
    fig3 = px.bar(
        region, x="Order Region", y="Order Profit Per Order", title="Regional Profitability",
        color="Order Profit Per Order", color_continuous_scale="RdYlGn",
    )
    fig3.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig3, width="stretch")

with tab2:
    col_c, col_d = st.columns(2)

    with col_c:
        st.subheader("Shipping Mode Distribution")
        shipping_counts = df["Shipping Mode"].value_counts().reset_index()
        shipping_counts.columns = ["Shipping Mode", "Count"]
        fig4 = px.pie(
            shipping_counts, names="Shipping Mode", values="Count",
            title="Orders by Shipping Mode", hole=0.45,
        )
        st.plotly_chart(fig4, width="stretch")

    with col_d:
        st.subheader("Late Delivery Risk by Market")
        late_risk = df.groupby("Market")["Late_delivery_risk"].mean().reset_index()
        late_risk["Late_delivery_risk"] = late_risk["Late_delivery_risk"] * 100
        fig5 = px.bar(
            late_risk.sort_values("Late_delivery_risk", ascending=False), x="Market",
            y="Late_delivery_risk", title="Late Delivery Risk % by Market",
            labels={"Late_delivery_risk": "Late Delivery Risk (%)"},
            color="Late_delivery_risk", color_continuous_scale="Reds", text_auto=".1f",
        )
        st.plotly_chart(fig5, width="stretch")

    if "Shipping Delay" in df.columns:
        st.subheader("Average Shipping Delay by Market")
        delay = df.groupby("Market")["Shipping Delay"].mean().reset_index()
        fig6 = px.bar(
            delay.sort_values("Shipping Delay", ascending=False), x="Market", y="Shipping Delay",
            title="Avg Shipping Delay (Actual − Scheduled Days)",
            color="Shipping Delay", color_continuous_scale="Oranges", text_auto=".2f",
        )
        st.plotly_chart(fig6, width="stretch")

with tab3:
    highest_market = market.loc[market["Order Profit Per Order"].idxmax()]
    lowest_market = market.loc[market["Order Profit Per Order"].idxmin()]

    col_e, col_f = st.columns(2)
    with col_e:
        st.success(f"🏆 **Highest Profit Market:** {highest_market['Market']} ({format_currency(highest_market['Order Profit Per Order'])})")
    with col_f:
        st.warning(f"⚠️ **Lowest Profit Market:** {lowest_market['Market']} ({format_currency(lowest_market['Order Profit Per Order'])})")

    sort_col = st.selectbox("Sort by", ["Sales", "Order Profit Per Order", "Customers"], index=0)
    st.dataframe(
        market.sort_values(sort_col, ascending=False).style.format({
            "Sales": "${:,.2f}", "Order Profit Per Order": "${:,.2f}",
        }),
        width="stretch",
    )