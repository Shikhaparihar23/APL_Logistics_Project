import streamlit as st

from utils.data_loader import get_filter_options


def sidebar_filters(df):
    """
    Render common sidebar filters (Market, Order Region, Customer Segment,
    Category, Shipping Mode) and return the filtered dataframe.
    Includes a reset button to restore all filters.
    """
    st.sidebar.header("🔎 Filters")

    if st.sidebar.button("↺ Reset Filters", width="stretch"):
        for key in ["f_market", "f_region", "f_segment", "f_category", "f_shipping"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

    options = get_filter_options(df)

    selected_markets = st.sidebar.multiselect(
        "Market", options=options["markets"], default=options["markets"], key="f_market"
    )
    selected_regions = st.sidebar.multiselect(
        "Order Region", options=options["regions"], default=options["regions"], key="f_region"
    )
    selected_segments = st.sidebar.multiselect(
        "Customer Segment", options=options["segments"], default=options["segments"], key="f_segment"
    )
    selected_categories = st.sidebar.multiselect(
        "Category", options=options["categories"], default=options["categories"], key="f_category"
    )
    selected_shipping = st.sidebar.multiselect(
        "Shipping Mode", options=options["shipping_modes"], default=options["shipping_modes"], key="f_shipping"
    )

    filtered_df = df[
        df["Market"].isin(selected_markets)
        & df["Order Region"].isin(selected_regions)
        & df["Customer Segment"].isin(selected_segments)
        & df["Category Name"].isin(selected_categories)
        & df["Shipping Mode"].isin(selected_shipping)
    ]

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Showing **{len(filtered_df):,}** of **{len(df):,}** orders")

    if filtered_df.empty:
        st.sidebar.warning("No data matches the selected filters.")

    return filtered_df


def show_empty_state():
    """Display a friendly message and stop page execution when df is empty."""
    st.warning("⚠️ No data available for the selected filters. Try adjusting the sidebar filters.")
    st.stop()


def format_currency(value) -> str:
    return f"${value:,.0f}"


def format_percent(value) -> str:
    return f"{value:,.1f}%"