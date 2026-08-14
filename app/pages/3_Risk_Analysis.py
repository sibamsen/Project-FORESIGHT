import streamlit as st
import pandas as pd
import requests
import matplotlib.pyplot as plt


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Inventory Risk Analysis",
    page_icon="⚠️",
    layout="wide"
)


# ============================================================
# FASTAPI CONFIGURATION
# ============================================================

from utils.config import API_URL


# ============================================================
# API FUNCTIONS
# ============================================================

@st.cache_data(ttl=300)
def get_risk_summary():

    response = requests.get(
        f"{API_URL}/risk/summary",
        timeout=30
    )

    response.raise_for_status()

    return response.json()


@st.cache_data(ttl=300)
def get_risk_distribution():

    response = requests.get(
        f"{API_URL}/risk/distribution",
        timeout=30
    )

    response.raise_for_status()

    return response.json()


@st.cache_data(ttl=300)
def get_risk_products(action):

    response = requests.get(
        f"{API_URL}/risk/products/{action}",
        timeout=60
    )

    response.raise_for_status()

    return response.json()


# ============================================================
# LOAD RISK DATA FROM FASTAPI
# ============================================================

try:

    summary = get_risk_summary()

    distribution = get_risk_distribution()

except requests.exceptions.ConnectionError:

    st.error(
        "❌ Unable to connect to the Project FORESIGHT FastAPI backend."
    )

    st.info(
        "Start FastAPI with:\n\n"
        "`uvicorn api.main:app --reload`"
    )

    st.stop()

except requests.exceptions.Timeout:

    st.error(
        "⏱️ The FastAPI request timed out."
    )

    st.info(
        "Please make sure the backend is running correctly."
    )

    st.stop()

except requests.exceptions.RequestException as e:

    st.error(
        f"❌ FastAPI request failed: {e}"
    )

    st.stop()


# ============================================================
# HEADER
# ============================================================

st.title("⚠️ Inventory Risk Analysis")

st.markdown(
    """
    Analyze inventory health, identify products requiring attention,
    and support data-driven inventory decisions using the Project
    FORESIGHT risk-scoring engine.
    """
)

st.divider()


# ============================================================
# RISK SUMMARY
# ============================================================

st.header("📊 Risk Distribution")


# ============================================================
# EXTRACT SUMMARY VALUES
# ============================================================

total_products = summary["total_products"]

markdown_count = summary["markdown"]

reorder_count = summary["reorder_now"]

healthy_count = summary["healthy"]

watch_count = summary["watch"]


# ============================================================
# SUMMARY METRICS
# ============================================================

col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    st.metric(
        "Total Products",
        f"{total_products:,}"
    )


with col2:

    st.metric(
        "Markdown",
        f"{markdown_count:,}"
    )


with col3:

    st.metric(
        "Reorder Now",
        f"{reorder_count:,}"
    )


with col4:

    st.metric(
        "Healthy",
        f"{healthy_count:,}"
    )


with col5:

    st.metric(
        "Watch",
        f"{watch_count:,}"
    )


st.divider()


# ============================================================
# PIE CHART
# ============================================================

distribution_df = pd.DataFrame(
    distribution
)


fig, ax = plt.subplots(
    figsize=(8, 6)
)


ax.pie(
    distribution_df["count"],
    labels=distribution_df["action"],
    autopct="%1.1f%%",
    startangle=90,
    pctdistance=0.70,
    labeldistance=1.08
)


ax.set_title(
    "Inventory Risk Distribution",
    pad=15
)


ax.axis("equal")


plt.tight_layout()


st.pyplot(
    fig,
    use_container_width=True
)


plt.close(fig)


# ============================================================
# DISTRIBUTION TABLE
# ============================================================

st.subheader(
    "📋 Risk Distribution Details"
)


display_distribution = distribution_df.copy()


display_distribution["count"] = (
    display_distribution["count"]
    .map(
        lambda x: f"{x:,}"
    )
)


display_distribution["percentage"] = (
    display_distribution["percentage"]
    .map(
        lambda x: f"{x:.2f}%"
    )
)


display_distribution.columns = [
    "Action",
    "Products",
    "Percentage"
]


st.dataframe(
    display_distribution,
    use_container_width=True,
    hide_index=True
)


st.divider()


# ============================================================
# FILTER BY ACTION
# ============================================================

st.header(
    "🔎 Filter by Action"
)


action_options = [
    item["action"]
    for item in distribution
]


selected_action = st.selectbox(
    "Choose Action",
    action_options
)


# ============================================================
# LOAD PRODUCTS FOR SELECTED ACTION
# ============================================================

try:

    product_response = get_risk_products(
        selected_action
    )

except requests.exceptions.ConnectionError:

    st.error(
        "❌ Unable to connect to the FastAPI backend."
    )

    st.stop()

except requests.exceptions.Timeout:

    st.error(
        "⏱️ Product request timed out."
    )

    st.stop()

except requests.exceptions.RequestException as e:

    st.error(
        f"❌ Unable to load products: {e}"
    )

    st.stop()


# ============================================================
# PRODUCT DATAFRAME
# ============================================================

products = product_response.get(
    "products",
    []
)


products_df = pd.DataFrame(
    products
)


# ============================================================
# PRODUCT COUNT
# ============================================================

st.write(
    f"**Total products: {len(products_df):,}**"
)


# ============================================================
# PRODUCT TABLE
# ============================================================

if not products_df.empty:

    st.dataframe(
        products_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No products found for this action."
    )


st.divider()


# ============================================================
# EXECUTIVE SUMMARY
# ============================================================

st.header(
    "📌 Executive Summary"
)


# ============================================================
# CALCULATE PERCENTAGES
# ============================================================

markdown_percentage = (
    markdown_count
    / total_products
    * 100
)


reorder_percentage = (
    reorder_count
    / total_products
    * 100
)


watch_percentage = (
    watch_count
    / total_products
    * 100
)


healthy_percentage = (
    healthy_count
    / total_products
    * 100
)


# ============================================================
# EXECUTIVE SUMMARY CONTENT
# ============================================================

st.markdown(
    f"""
    - **{markdown_percentage:.2f}%** of products require markdown strategies.

    - **{reorder_percentage:.2f}%** of products need immediate replenishment.

    - **{watch_percentage:.2f}%** of products should be monitored closely.

    - **{healthy_percentage:.2f}%** of products are currently classified as healthy.

    - Inventory optimization can help reduce stockouts,
      control excess inventory, and improve profitability.
    """
)


st.divider()


# ============================================================
# KEY BUSINESS INSIGHT
# ============================================================

st.header(
    "💡 Key Business Insight"
)


# ============================================================
# INVENTORY SURPLUS INSIGHT
# ============================================================

st.info(
    f"""
    **Inventory surplus is the dominant risk.**

    {markdown_percentage:.2f}% of products are classified as
    **MARKDOWN**. This suggests that reducing excess inventory
    through promotional campaigns, discounts, or optimized pricing
    should be a major business priority.
    """
)


# ============================================================
# REPLENISHMENT INSIGHT
# ============================================================

st.warning(
    f"""
    **Replenishment is also a significant priority.**

    {reorder_percentage:.2f}% of products are classified as
    **REORDER NOW**. These products should be prioritized to
    reduce potential stockout risk.
    """
)


# ============================================================
# HEALTHY INVENTORY INSIGHT
# ============================================================

st.warning(
    f"""
    **The proportion of healthy inventory is relatively low.**

    Only {healthy_percentage:.2f}% of products are currently
    classified as **HEALTHY**. Inventory policies should therefore
    be reviewed regularly.
    """
)


# ============================================================
# OVERALL BUSINESS RECOMMENDATION
# ============================================================

st.success(
    """
    **Overall recommendation:** Prioritize excess-inventory reduction
    while simultaneously protecting the availability of products
    requiring immediate replenishment.
    """
)


st.divider()


# ============================================================
# RECOMMENDED ACTIONS
# ============================================================

st.header(
    "💡 Recommended Actions"
)


# ============================================================
# REORDER ACTION
# ============================================================

st.success(
    f"""
    ✅ **Immediately reorder products marked as REORDER NOW.**

    There are **{reorder_count:,} products** requiring immediate
    replenishment to reduce the risk of stockouts.
    """
)


# ============================================================
# WATCH ACTION
# ============================================================

st.warning(
    f"""
    ⚠️ **Monitor WATCH products carefully.**

    There are **{watch_count:,} products** that require closer
    inventory monitoring before taking further action.
    """
)


# ============================================================
# MARKDOWN ACTION
# ============================================================

st.info(
    f"""
    📦 **Launch promotional campaigns or markdown strategies
    for MARKDOWN products.**

    There are **{markdown_count:,} products** classified as
    markdown candidates. Promotional pricing can help reduce
    excess inventory.
    """
)


# ============================================================
# HEALTHY ACTION
# ============================================================

st.success(
    f"""
    💰 **Maintain the current stock strategy for HEALTHY products.**

    There are **{healthy_count:,} healthy products** that currently
    do not require major inventory intervention.
    """
)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Project FORESIGHT • Inventory Risk Analysis powered by FastAPI"
)