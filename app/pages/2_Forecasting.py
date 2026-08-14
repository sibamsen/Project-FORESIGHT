import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import requests


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Demand Forecasting",
    page_icon="🔮",
    layout="wide"
)


# =========================================================
# API CONFIGURATION
# =========================================================

from utils.config import API_URL


# =========================================================
# HELPER FUNCTIONS
# =========================================================

@st.cache_data(ttl=300)
def get_available_skus():
    """
    Get the list of available SKUs from FastAPI.

    This is lightweight compared with loading the entire
    weekly_sales dataset into Streamlit.
    """

    response = requests.get(
        f"{API_URL}/skus",
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    # Support either:
    # {"skus": [...]}
    # or
    # [...]
    if isinstance(data, dict):

        skus = data.get("skus", [])

    else:

        skus = data

    return sorted(skus)


@st.cache_data(ttl=300)
def get_sku_history(sku_id):
    """
    Get historical demand only for the selected SKU.

    This replaces loading the complete weekly_sales
    dataframe.
    """

    response = requests.get(
        f"{API_URL}/forecast/history/{sku_id}",
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    return result


def generate_forecast(sku_id):
    """
    Generate six-week forecast through FastAPI.
    """

    response = requests.post(
        f"{API_URL}/predict",
        json={
            "sku_id": sku_id
        },
        timeout=60
    )

    return response


# =========================================================
# PAGE TITLE
# =========================================================

st.title("🔮 Demand Forecasting")

st.markdown(
    """
    This module uses the trained forecasting model through
    the Project FORESIGHT FastAPI backend to generate
    six-week demand forecasts for individual SKUs.
    """
)

st.markdown("---")


# =========================================================
# LOAD SKU LIST
# =========================================================

st.subheader("🎯 Select Product")


try:

    available_skus = get_available_skus()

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
        "❌ SKU request timed out."
    )

    st.stop()

except requests.exceptions.HTTPError as e:

    st.error(
        f"❌ FastAPI returned an HTTP error: {e}"
    )

    st.stop()

except Exception as e:

    st.error(
        f"❌ Could not load SKU list: {e}"
    )

    st.stop()


if not available_skus:

    st.warning(
        "No SKUs are available."
    )

    st.stop()


selected_sku = st.selectbox(
    "Select SKU",
    available_skus
)


# =========================================================
# LOAD ONLY SELECTED SKU HISTORY
# =========================================================

try:

    history_result = get_sku_history(
        selected_sku
    )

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
        "❌ Historical demand request timed out."
    )

    st.stop()

except requests.exceptions.HTTPError as e:

    st.error(
        f"❌ FastAPI returned an HTTP error: {e}"
    )

    st.stop()

except Exception as e:

    st.error(
        f"❌ Could not load historical data: {e}"
    )

    st.stop()


# =========================================================
# CONVERT API RESPONSE TO DATAFRAME
# =========================================================

history_data = history_result.get(
    "data",
    []
)


sku_history = pd.DataFrame(
    history_data
)


if sku_history.empty:

    st.warning(
        f"No historical demand data found for {selected_sku}."
    )

    st.stop()


# ---------------------------------------------------------
# Date conversion
# ---------------------------------------------------------

sku_history["date"] = pd.to_datetime(
    sku_history["date"]
)


sku_history = sku_history.sort_values(
    "date"
).reset_index(
    drop=True
)


# =========================================================
# FORECAST DATASET INFORMATION
# =========================================================

st.subheader("📊 Forecast Dataset")


total_records = history_result.get(
    "total_records",
    len(sku_history)
)


col1, col2 = st.columns(2)


col1.metric(
    "Selected SKU",
    selected_sku
)


col2.metric(
    "Historical Records",
    f"{total_records:,}"
)


# =========================================================
# SHOW SELECTED SKU DATA
# =========================================================

with st.expander(
    "View Historical Demand Data"
):

    st.dataframe(
        sku_history,
        use_container_width=True,
        hide_index=True
    )


st.markdown("---")


# =========================================================
# HISTORICAL DEMAND
# =========================================================

st.subheader(
    f"📈 Historical Demand — {selected_sku}"
)


fig, ax = plt.subplots(
    figsize=(12, 5)
)


ax.plot(
    sku_history["date"],
    sku_history["quantity"],
    linewidth=1.8
)


ax.set_xlabel(
    "Date"
)

ax.set_ylabel(
    "Quantity"
)

ax.set_title(
    f"Historical Demand Trend for {selected_sku}"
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
# FORECAST
# =========================================================

st.markdown("---")

st.subheader(
    "🔮 ML Demand Forecast"
)


if st.button(
    "Generate 6-Week Forecast",
    type="primary"
):

    with st.spinner(
        f"Generating forecast for {selected_sku}..."
    ):

        try:

            response = generate_forecast(
                selected_sku
            )


            # -------------------------------------------------
            # SUCCESS
            # -------------------------------------------------

            if response.status_code == 200:

                result = response.json()

                st.session_state[
                    "forecast_result"
                ] = result

                st.session_state[
                    "forecast_sku"
                ] = selected_sku

                st.success(
                    "✅ Six-week forecast generated successfully."
                )


            # -------------------------------------------------
            # SKU NOT FOUND
            # -------------------------------------------------

            elif response.status_code == 404:

                st.error(
                    f"❌ SKU {selected_sku} was not found."
                )


            # -------------------------------------------------
            # VALIDATION ERROR
            # -------------------------------------------------

            elif response.status_code == 422:

                st.error(
                    "❌ Invalid request sent to the forecasting API."
                )

                try:

                    st.json(
                        response.json()
                    )

                except Exception:

                    st.write(
                        response.text
                    )


            # -------------------------------------------------
            # OTHER API ERROR
            # -------------------------------------------------

            else:

                st.error(
                    f"""
                    ❌ Forecast API Error

                    Status Code: {response.status_code}
                    """
                )

                try:

                    st.json(
                        response.json()
                    )

                except Exception:

                    st.write(
                        response.text
                    )


        except requests.exceptions.ConnectionError:

            st.error(
                """
                ❌ Could not connect to FastAPI.

                Make sure the backend is running:

                `uvicorn api.main:app --reload`
                """
            )


        except requests.exceptions.Timeout:

            st.error(
                "❌ Forecast API request timed out."
            )


        except Exception as e:

            st.error(
                f"❌ Unexpected error: {e}"
            )


# =========================================================
# DISPLAY FORECAST
# =========================================================

if (
    "forecast_result" in st.session_state
    and
    st.session_state.get(
        "forecast_sku"
    ) == selected_sku
):

    result = st.session_state[
        "forecast_result"
    ]


    # =====================================================
    # GET FORECAST VALUES
    # =====================================================

    forecast_dates = result.get(
        "forecast_dates",
        []
    )

    forecast_values = result.get(
        "forecast",
        []
    )

    average_forecast = result.get(
        "average_forecast",
        0
    )

    latest_demand = result.get(
        "latest_demand",
        0
    )

    risk = result.get(
        "risk",
        "UNKNOWN"
    )


    # =====================================================
    # FORECAST SUMMARY
    # =====================================================

    st.markdown("---")

    st.subheader(
        "📌 Forecast Summary"
    )


    col1, col2, col3, col4 = st.columns(4)


    col1.metric(
        "Latest Demand",
        f"{latest_demand:,.0f}"
    )


    col2.metric(
        "Average Forecast",
        f"{average_forecast:,.2f}"
    )


    col3.metric(
        "Forecast Horizon",
        "6 Weeks"
    )


    col4.metric(
        "Inventory Risk",
        risk
    )


    # =====================================================
    # FORECAST TABLE
    # =====================================================

    st.markdown("---")

    st.subheader(
        "📅 Six-Week Forecast"
    )


    forecast_df = pd.DataFrame({

        "Week": pd.to_datetime(
            forecast_dates
        ).strftime(
            "%Y-%m-%d"
        ),

        "Predicted Demand": forecast_values

    })


    forecast_df[
        "Predicted Demand"
    ] = forecast_df[
        "Predicted Demand"
    ].round(2)


    st.dataframe(
        forecast_df,
        use_container_width=True,
        hide_index=True
    )


    # =====================================================
    # FORECAST CHART
    # =====================================================

    st.markdown("---")

    st.subheader(
        "📈 Demand Forecast Trend"
    )


    forecast_dates_plot = pd.to_datetime(
        forecast_dates
    )


    fig, ax = plt.subplots(
        figsize=(12, 5)
    )


    # Historical demand

    ax.plot(
        sku_history["date"],
        sku_history["quantity"],
        label="Historical Demand",
        linewidth=1.8
    )


    # Forecast

    ax.plot(
        forecast_dates_plot,
        forecast_values,
        marker="o",
        linestyle="--",
        linewidth=2,
        label="ML Forecast"
    )


    ax.set_xlabel(
        "Date"
    )

    ax.set_ylabel(
        "Demand"
    )


    ax.set_title(
        f"Demand Forecast for {selected_sku}"
    )


    ax.grid(
        alpha=0.3
    )


    ax.legend()


    plt.xticks(
        rotation=45
    )


    plt.tight_layout()


    st.pyplot(
        fig,
        use_container_width=True
    )


    # =====================================================
    # INVENTORY RECOMMENDATION
    # =====================================================

    st.markdown("---")

    st.subheader(
        "⚠️ Inventory Recommendation"
    )


    if risk == "REORDER NOW":

        st.error(
            """
            🔴 **REORDER NOW**

            This product requires immediate replenishment
            to reduce the risk of stockouts.
            """
        )


    elif risk == "WATCH":

        st.warning(
            """
            🟡 **WATCH**

            Monitor inventory levels closely before taking
            further action.
            """
        )


    elif risk == "MARKDOWN":

        st.info(
            """
            🔵 **MARKDOWN**

            Consider promotional pricing or markdown
            strategies to reduce excess inventory.
            """
        )


    elif risk == "HEALTHY":

        st.success(
            """
            🟢 **HEALTHY**

            Current inventory position appears healthy.
            No immediate inventory intervention is required.
            """
        )


    else:

        st.warning(
            f"Risk status: **{risk}**"
        )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "Project FORESIGHT • Demand Forecasting powered by FastAPI"
)