import streamlit as st
import plotly.express as px
from utils.data_loader import load_data
from utils.helper import sidebar_filters, show_empty_state, format_currency
from utils.style import inject_css

st.set_page_config(page_title="Product Analysis", page_icon="📦", layout="wide")
inject_css()

st.title("📦 Product Analysis")
st.caption("Category and product-level sales, profit, and margin performance.")

df = load_data()
df = sidebar_filters(df)

if df.empty:
    show_empty_state()

product_profit = (
    df.groupby(["Category Name", "Product Name"])
    .agg({"Sales": "sum", "Order Profit Per Order": "sum", "Order Item Quantity": "sum"})
    .reset_index()
)
product_profit["Margin %"] = (
    product_profit["Order Profit Per Order"] / product_profit["Sales"].replace(0, 1)
) * 100

# --- KPIs ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Products", f"{product_profit['Product Name'].nunique():,}")
c2.metric("Total Sales", format_currency(product_profit["Sales"].sum()))
c3.metric("Total Profit", format_currency(product_profit["Order Profit Per Order"].sum()))
c4.metric("Avg Margin", f"{product_profit['Margin %'].mean():.1f}%")

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🏷️ Category Drilldown", "📈 Sales vs Margin", "📋 Explorer"])

with tab1:
    category_summary = (
        df.groupby("Category Name")
        .agg({"Sales": "sum", "Order Profit Per Order": "sum"})
        .reset_index()
    )

    fig1 = px.bar(
        category_summary.sort_values("Order Profit Per Order", ascending=False),
        x="Category Name", y="Order Profit Per Order", color="Sales",
        title="Category Profitability (click a bar to drill down)",
        text_auto=".2s",
    )
    fig1.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig1, width="stretch")

    categories = sorted(product_profit["Category Name"].dropna().unique().tolist())
    selected_category = st.selectbox("🔎 Drill into a category", ["All Categories"] + categories)

    drill_df = product_profit if selected_category == "All Categories" else product_profit[
        product_profit["Category Name"] == selected_category
    ]

    top_products = drill_df.nlargest(10, "Order Profit Per Order")
    fig_drill = px.bar(
        top_products, x="Product Name", y="Order Profit Per Order",
        color="Margin %", title=f"Top Products — {selected_category}",
        text_auto=".2s",
    )
    fig_drill.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_drill, width="stretch")

with tab2:
    col_a, col_b = st.columns(2)

    with col_a:
        fig2 = px.scatter(
            product_profit, x="Sales", y="Margin %", size="Order Item Quantity",
            color="Category Name", hover_name="Product Name",
            title="Sales vs Margin Analysis (by category)",
        )
        st.plotly_chart(fig2, width="stretch")

    with col_b:
        n_top = st.slider("Top N products by units sold", 5, 25, 10, key="top_qty")
        top_qty = product_profit.nlargest(n_top, "Order Item Quantity")
        fig3 = px.bar(
            top_qty, x="Product Name", y="Order Item Quantity",
            title=f"Top {n_top} Products by Units Sold", text_auto=True,
            color="Category Name",
        )
        fig3.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig3, width="stretch")

    st.subheader("Best & Worst Margin Products")
    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("**🏆 Highest Margin**")
        best = product_profit.nlargest(10, "Margin %")[["Product Name", "Sales", "Margin %"]]
        st.dataframe(best.style.format({"Sales": "${:,.2f}", "Margin %": "{:.1f}%"}), width="stretch")
    with col_d:
        st.markdown("**⚠️ Lowest Margin**")
        worst = product_profit.nsmallest(10, "Margin %")[["Product Name", "Sales", "Margin %"]]
        st.dataframe(worst.style.format({"Sales": "${:,.2f}", "Margin %": "{:.1f}%"}), width="stretch")

with tab3:
    search = st.text_input("🔍 Search Product Name", "")
    min_margin, max_margin = st.slider(
        "Filter by Margin % range",
        float(product_profit["Margin %"].min()),
        float(product_profit["Margin %"].max()),
        (float(product_profit["Margin %"].min()), float(product_profit["Margin %"].max())),
    )

    explore = product_profit[
        (product_profit["Margin %"] >= min_margin) & (product_profit["Margin %"] <= max_margin)
    ]
    if search:
        explore = explore[explore["Product Name"].str.contains(search, case=False, na=False)]

    st.dataframe(
        explore.sort_values("Order Profit Per Order", ascending=False).style.format({
            "Sales": "${:,.2f}", "Order Profit Per Order": "${:,.2f}", "Margin %": "{:.1f}%",
        }),
        width="stretch", height=420,
    )