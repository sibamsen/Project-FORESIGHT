import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import requests


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="KPI Dashboard",
    page_icon="📈",
    layout="wide"
)


# =========================================================
# API CONFIGURATION
# =========================================================

from utils.config import API_URL


# =========================================================
# API HELPER
# =========================================================

def api_get(endpoint, params=None, timeout=30):
    """
    Send GET request to FastAPI and return JSON response.
    """

    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=timeout
    )

    response.raise_for_status()

    return response.json()


# =========================================================
# CACHED API FUNCTIONS
# =========================================================

@st.cache_data(ttl=300)
def get_categories():

    result = api_get(
        "/kpi/categories"
    )

    return result.get(
        "categories",
        []
    )


@st.cache_data(ttl=300)
def get_skus(category):

    result = api_get(
        f"/kpi/skus/{category}"
    )

    return result.get(
        "skus",
        []
    )


@st.cache_data(ttl=60)
def get_kpi_summary(
    category,
    sku
):

    return api_get(
        "/kpi/summary",
        params={
            "category": category,
            "sku": sku
        }
    )


@st.cache_data(ttl=60)
def get_monthly_revenue(
    category,
    sku
):

    result = api_get(
        "/kpi/monthly-revenue",
        params={
            "category": category,
            "sku": sku
        }
    )

    return result.get(
        "data",
        []
    )


@st.cache_data(ttl=60)
def get_top_categories(
    category,
    sku
):

    result = api_get(
        "/kpi/top-categories",
        params={
            "category": category,
            "sku": sku
        }
    )

    return result.get(
        "data",
        []
    )


@st.cache_data(ttl=300)
def get_inventory_distribution():

    result = api_get(
        "/risk/distribution"
    )

    return result


@st.cache_data(ttl=300)
def get_revenue_risk():

    result = api_get(
        "/kpi/revenue-risk"
    )

    return result.get(
        "data",
        []
    )


# =========================================================
# PAGE TITLE
# =========================================================

st.title("📈 KPI Dashboard")

st.markdown(
    """
    Executive overview of revenue, profitability,
    customer activity and inventory risk.
    """
)

st.markdown("---")


# =========================================================
# CHECK FASTAPI CONNECTION
# =========================================================

try:

    categories = get_categories()

except requests.exceptions.ConnectionError:

    st.error(
        """
        ❌ Could not connect to FastAPI.

        Start the backend with:

        `uvicorn api.main:app --reload`
        """
    )

    st.stop()

except requests.exceptions.Timeout:

    st.error(
        "❌ FastAPI request timed out."
    )

    st.stop()

except Exception as e:

    st.error(
        f"❌ Could not load dashboard data: {e}"
    )

    st.stop()


# =========================================================
# DASHBOARD FILTERS
# =========================================================

st.subheader(
    "🎯 Dashboard Filters"
)


col1, col2 = st.columns(2)


# =========================================================
# CATEGORY FILTER
# =========================================================

with col1:

    selected_category = st.selectbox(
        "Select Category",
        ["All Categories"] + categories
    )


# =========================================================
# SKU FILTER
# =========================================================

category_api_value = (
    "ALL"
    if selected_category == "All Categories"
    else selected_category
)


try:

    sku_options = get_skus(
        category_api_value
    )

except Exception as e:

    st.error(
        f"❌ Could not load SKU list: {e}"
    )

    sku_options = []


with col2:

    selected_sku = st.selectbox(
        "Select SKU",
        ["All SKUs"] + sku_options
    )


# =========================================================
# API FILTER VALUES
# =========================================================

api_category = (
    "ALL"
    if selected_category == "All Categories"
    else selected_category
)


api_sku = (
    "ALL"
    if selected_sku == "All SKUs"
    else selected_sku
)


# =========================================================
# LOAD KPI SUMMARY
# =========================================================

try:

    kpi = get_kpi_summary(
        api_category,
        api_sku
    )

except Exception as e:

    st.error(
        f"❌ Could not load KPI summary: {e}"
    )

    st.stop()


# =========================================================
# KPI VALUES
# =========================================================

revenue = float(
    kpi.get(
        "revenue",
        0
    )
)

profit = float(
    kpi.get(
        "profit",
        0
    )
)

customers = int(
    kpi.get(
        "customers",
        0
    )
)

products = int(
    kpi.get(
        "products",
        0
    )
)

stores = int(
    kpi.get(
        "stores",
        0
    )
)


# =========================================================
# KPI CARDS
# =========================================================

st.markdown("---")


col1, col2, col3, col4, col5 = st.columns(5)


col1.metric(
    "Revenue",
    f"₹ {revenue / 1e9:.2f} B"
)


col2.metric(
    "Profit",
    f"₹ {profit / 1e9:.2f} B"
)


col3.metric(
    "Customers",
    f"{customers:,}"
)


col4.metric(
    "Products",
    f"{products:,}"
)


col5.metric(
    "Stores",
    f"{stores:,}"
)


# =========================================================
# MONTHLY REVENUE
# =========================================================

st.markdown("---")


st.subheader(
    "📅 Monthly Revenue Trend"
)


try:

    monthly_data = get_monthly_revenue(
        api_category,
        api_sku
    )

except Exception as e:

    st.error(
        f"❌ Could not load monthly revenue: {e}"
    )

    monthly_data = []


if not monthly_data:

    st.warning(
        "No revenue data available for the selected filters."
    )

else:

    monthly_df = pd.DataFrame(
        monthly_data
    )


    monthly_df["month"] = pd.to_datetime(
        monthly_df["month"]
    )


    monthly_df = monthly_df.sort_values(
        "month"
    )


    fig, ax = plt.subplots(
        figsize=(14, 5)
    )


    ax.plot(
        monthly_df["month"],
        monthly_df["revenue"],
        linewidth=2
    )


    ax.set_xlabel(
        "Month"
    )


    ax.set_ylabel(
        "Revenue (₹)"
    )


    ax.set_title(
        "Monthly Revenue"
    )


    ax.grid(
        alpha=0.3
    )


    plt.xticks(
        rotation=45
    )


    plt.tight_layout()


    st.pyplot(
        fig,
        use_container_width=True
    )


# =========================================================
# INVENTORY RISK DISTRIBUTION
# =========================================================

st.markdown("---")


st.subheader(
    "⚠️ Inventory Risk Distribution"
)


try:

    risk_distribution = (
        get_inventory_distribution()
    )

except Exception as e:

    st.error(
        f"❌ Could not load inventory risk data: {e}"
    )

    risk_distribution = []


# =========================================================
# RISK KPI CARDS
# =========================================================

if risk_distribution:

    risk_df = pd.DataFrame(
        risk_distribution
    )

    if not risk_df.empty:

        risk_lookup = {
            row["action"]: int(
                row["count"]
            )
            for _, row
            in risk_df.iterrows()
        }


        total_products = sum(
            risk_lookup.values()
        )


        markdown_count = risk_lookup.get(
            "MARKDOWN",
            0
        )


        reorder_count = risk_lookup.get(
            "REORDER NOW",
            0
        )


        healthy_count = risk_lookup.get(
            "HEALTHY",
            0
        )


        watch_count = risk_lookup.get(
            "WATCH",
            0
        )


        col1, col2, col3, col4, col5 = (
            st.columns(5)
        )


        col1.metric(
            "Total Products",
            f"{total_products:,}"
        )


        col2.metric(
            "Markdown",
            f"{markdown_count:,}"
        )


        col3.metric(
            "Reorder Now",
            f"{reorder_count:,}"
        )


        col4.metric(
            "Healthy",
            f"{healthy_count:,}"
        )


        col5.metric(
            "Watch",
            f"{watch_count:,}"
        )


        # =================================================
        # RISK CHART
        # =================================================

        fig, ax = plt.subplots(
            figsize=(10, 5)
        )


        ax.bar(
            risk_df["action"],
            risk_df["count"]
        )


        ax.set_xlabel(
            "Recommended Action"
        )


        ax.set_ylabel(
            "Number of Products"
        )


        ax.set_title(
            "Inventory Action Distribution"
        )


        plt.xticks(
            rotation=30
        )


        plt.tight_layout()


        st.pyplot(
            fig,
            use_container_width=True
        )


# =========================================================
# TOP CATEGORIES
# =========================================================

st.markdown("---")


st.subheader(
    "🛒 Top Categories"
)


try:

    category_data = get_top_categories(
        api_category,
        api_sku
    )

except Exception as e:

    st.error(
        f"❌ Could not load category data: {e}"
    )

    category_data = []


if category_data:

    category_df = pd.DataFrame(
        category_data
    )


    category_df = category_df.sort_values(
        "revenue",
        ascending=False
    )


    fig, ax = plt.subplots(
        figsize=(12, 5)
    )


    ax.bar(
        category_df["category"],
        category_df["revenue"]
    )


    ax.set_title(
        "Top Revenue Categories"
    )


    ax.set_xlabel(
        "Category"
    )


    ax.set_ylabel(
        "Revenue (₹)"
    )


    plt.xticks(
        rotation=45,
        ha="right"
    )


    plt.tight_layout()


    st.pyplot(
        fig,
        use_container_width=True
    )

else:

    st.warning(
        "No category revenue data available."
    )


# =========================================================
# TOP REVENUE-AT-RISK PRODUCTS
# =========================================================

st.markdown("---")


st.subheader(
    "🚨 Top Revenue-at-Risk Products"
)


try:

    revenue_risk_data = get_revenue_risk()

except Exception as e:

    st.error(
        f"❌ Could not load revenue-at-risk data: {e}"
    )

    revenue_risk_data = []


if revenue_risk_data:

    revenue_risk_df = pd.DataFrame(
        revenue_risk_data
    )


    revenue_risk_df = (
        revenue_risk_df
        .rename(
            columns={
                "sku_id": "SKU",
                "revenue": "Revenue at Risk (₹)"
            }
        )
    )


    revenue_risk_df[
        "Revenue at Risk (₹)"
    ] = revenue_risk_df[
        "Revenue at Risk (₹)"
    ].round(2)


    st.dataframe(
        revenue_risk_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No revenue-at-risk products found."
    )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")


st.caption(
    "Project FORESIGHT • KPI Dashboard powered by FastAPI"
)