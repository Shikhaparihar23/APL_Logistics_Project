import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.data_loader import load_data
from utils.helper import sidebar_filters, show_empty_state, format_currency
from utils.style import inject_css

st.set_page_config(page_title="What-If Simulator", page_icon="🧪", layout="wide")
inject_css()

st.title("🧪 Discount What-If Simulator")
st.caption(
    "Estimate how changing discount rates would affect profit, "
    "based on the historical relationship between discount and profit in your filtered data."
)

df = load_data()
df = sidebar_filters(df)

if df.empty:
    show_empty_state()

# --- Fit a simple linear model: profit ratio vs discount rate ---
x = df["Order Item Discount Rate"].values
y = df["Order Item Profit Ratio"].values

mask = ~(np.isnan(x) | np.isnan(y))
x, y = x[mask], y[mask]

if len(x) < 2:
    st.info("Not enough data to fit a model for the current filter selection.")
    st.stop()

slope, intercept = np.polyfit(x, y, 1)

st.markdown("### 🎛️ Adjust Discount Rate")

col1, col2 = st.columns([1, 2])

with col1:
    current_avg_discount = float(df["Order Item Discount Rate"].mean())
    new_discount = st.slider(
        "Hypothetical average discount rate",
        min_value=0.0, max_value=0.30, step=0.01,
        value=round(current_avg_discount, 2),
        format="%.2f",
    )

    predicted_ratio = slope * new_discount + intercept
    current_ratio = df["Order Item Profit Ratio"].mean()

    predicted_profit = predicted_ratio * df["Sales"].sum()
    current_profit = df["Order Profit Per Order"].sum()
    delta = predicted_profit - current_profit

    st.metric("Current Avg Discount", f"{current_avg_discount * 100:.1f}%")
    st.metric("Simulated Avg Discount", f"{new_discount * 100:.1f}%")
    st.metric(
        "Projected Total Profit",
        format_currency(predicted_profit),
        delta=format_currency(delta),
        delta_color="normal" if delta >= 0 else "inverse",
    )

with col2:
    sim_range = np.linspace(0, 0.30, 31)
    sim_profit_ratio = slope * sim_range + intercept
    sim_profit_total = sim_profit_ratio * df["Sales"].sum()

    sim_df = pd.DataFrame({
        "Discount Rate": sim_range,
        "Projected Total Profit": sim_profit_total,
    })

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=sim_df["Discount Rate"], y=sim_df["Projected Total Profit"],
        mode="lines", name="Projected Profit", line=dict(color="#6C5CE7", width=3),
    ))
    fig.add_trace(go.Scatter(
        x=[new_discount], y=[predicted_profit],
        mode="markers", name="Selected Scenario",
        marker=dict(color="#00B894", size=14, symbol="star"),
    ))
    fig.add_trace(go.Scatter(
        x=[current_avg_discount], y=[current_profit],
        mode="markers", name="Current Average",
        marker=dict(color="#F5B70F", size=12),
    ))
    fig.update_layout(
        title="Projected Total Profit vs Discount Rate",
        xaxis_title="Average Discount Rate", yaxis_title="Total Profit ($)",
        xaxis_tickformat=".0%",
    )
    st.plotly_chart(fig, width="stretch")

st.markdown("---")
st.markdown("### 📐 Model Details")

m1, m2, m3 = st.columns(3)
m1.metric("Slope (profit ratio per +1 discount)", f"{slope:.3f}")
m2.metric("Intercept (profit ratio at 0% discount)", f"{intercept:.3f}")
m3.metric("Sample Size", f"{len(x):,}")

st.info(
    "ℹ️ This is a simple linear approximation based on filtered historical data — "
    "useful for directional 'what-if' exploration, not a precise forecast. "
    "Results are most reliable near the range of discount rates actually observed in the data."
)