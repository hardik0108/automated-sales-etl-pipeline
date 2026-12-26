
import sys
from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv


# Project setup
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "src"))

load_dotenv(BASE / ".env")

from extract import extract_data
from transform import transform_data
from load import load_data, get_connection


# Page settings
st.set_page_config(
    page_title="Sales Analytics",
    page_icon="📊",
    layout="wide"
)


# Dashboard styling
st.markdown("""
<style>
.stApp {
    background-color: #101820;
    color: white;
}

[data-testid="stMetric"] {
    background-color: #1c2935;
    padding: 18px;
    border-radius: 10px;
    border: 1px solid #344454;
}

[data-testid="stMetricLabel"] {
    color: #b8c4ce;
}

[data-testid="stMetricValue"] {
    color: #f2aa4c;
}

h1, h2, h3 {
    color: #f2aa4c;
}

.stButton button {
    background-color: #f2aa4c;
    color: #101820;
    border-radius: 8px;
    font-weight: bold;
    border: none;
}
</style>
""", unsafe_allow_html=True)


# Database connection
def get_sales():
    connection = get_connection()

    try:
        return pd.read_sql(
            "SELECT * FROM staging_sales",
            connection
        )
    finally:
        connection.close()


# Run ETL pipeline
def run_etl(uploaded_file=None):

    if uploaded_file is not None:
        raw_data = pd.read_csv(uploaded_file)
    else:
        raw_data = extract_data()

    if raw_data is None or raw_data.empty:
        raise ValueError("No data available.")

    required_columns = [
        "order_id",
        "customer_id",
        "product_id",
        "quantity",
        "unit_price",
        "order_date"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in raw_data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing CSV columns: {', '.join(missing_columns)}"
        )

    clean_data = transform_data(raw_data)

    if clean_data is None or clean_data.empty:
        raise ValueError("No valid records found.")

    load_data(clean_data)

    return {
        "extracted": len(raw_data),
        "cleaned": len(clean_data),
        "removed": len(raw_data) - len(clean_data),
        "time": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    }


# Header
st.title("Sales Analytics Dashboard")
st.markdown("---")


# Sidebar
with st.sidebar:

    st.title("Dashboard")

    st.markdown("### Data Source")

    source = st.radio(
        "Choose data source",
        ["Project CSV", "Upload CSV"]
    )

    uploaded_file = None

    if source == "Upload CSV":
        uploaded_file = st.file_uploader(
            "Select sales CSV",
            type=["csv"]
        )

    st.markdown("---")

    st.warning(
        "Running the pipeline replaces the existing staging data."
    )

    run_button = st.button(
        "Run ETL Pipeline",
        use_container_width=True
    )


# Execute pipeline
if run_button:

    if source == "Upload CSV" and uploaded_file is None:
        st.error("Please upload a CSV file.")

    else:
        try:
            with st.spinner("Processing sales data..."):

                result = run_etl(uploaded_file)

                st.session_state["last_run"] = result

            st.success("Pipeline completed successfully!")

        except Exception as error:
            st.error(f"Pipeline failed: {error}")


# Pipeline status
if "last_run" in st.session_state:

    result = st.session_state["last_run"]

    st.subheader("Pipeline Status")

    c1, c2, c3 = st.columns(3)

    c1.metric("Extracted", f"{result['extracted']:,}")
    c2.metric("Cleaned", f"{result['cleaned']:,}")
    c3.metric("Removed", f"{result['removed']:,}")

    st.caption(f"Last successful run: {result['time']}")

    st.markdown("---")


# Load database records
try:
    df = get_sales()

except Exception as error:
    st.error(f"Unable to load sales data: {error}")
    st.stop()


if df.empty:
    st.info("No sales data available. Run the pipeline first.")
    st.stop()


# Prepare data
df["order_date"] = pd.to_datetime(
    df["order_date"],
    errors="coerce"
)

df["total_amount"] = pd.to_numeric(
    df["total_amount"],
    errors="coerce"
)

df["quantity"] = pd.to_numeric(
    df["quantity"],
    errors="coerce"
)

df = df.dropna(subset=["order_date", "total_amount"])


if df.empty:
    st.warning("No valid sales records available.")
    st.stop()


# Data quality
st.subheader("Data Quality")

quality1, quality2, quality3 = st.columns(3)

quality1.metric("Total Records", f"{len(df):,}")

quality2.metric(
    "Missing Values",
    f"{int(df.isnull().sum().sum()):,}"
)

quality3.metric(
    "Duplicate Records",
    f"{int(df.duplicated().sum()):,}"
)

st.markdown("---")


# Filters
st.subheader("Sales Filters")

with st.sidebar:

    st.markdown("### Filter Sales")

    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()

    date_range = st.date_input(
        "Select date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    customer_options = ["All"] + sorted(
        df["customer_id"].dropna().unique().tolist()
    )

    selected_customer = st.selectbox(
        "Customer",
        customer_options
    )

    product_options = ["All"] + sorted(
        df["product_id"].dropna().unique().tolist()
    )

    selected_product = st.selectbox(
        "Product",
        product_options
    )


# Apply filters
filtered_df = df.copy()

if isinstance(date_range, (tuple, list)):

    if len(date_range) == 2:
        start_date, end_date = date_range

        filtered_df = filtered_df[
            (filtered_df["order_date"].dt.date >= start_date) &
            (filtered_df["order_date"].dt.date <= end_date)
        ]

if selected_customer != "All":

    filtered_df = filtered_df[
        filtered_df["customer_id"] == selected_customer
    ]

if selected_product != "All":

    filtered_df = filtered_df[
        filtered_df["product_id"] == selected_product
    ]


# Sales overview
st.subheader("Sales Overview")

total_revenue = filtered_df["total_amount"].sum()
total_orders = filtered_df["order_id"].nunique()
total_customers = filtered_df["customer_id"].nunique()
total_items = filtered_df["quantity"].sum()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
c2.metric("Total Orders", f"{total_orders:,}")
c3.metric("Total Customers", f"{total_customers:,}")
c4.metric("Items Sold", f"{total_items:,.0f}")

st.markdown("---")


if filtered_df.empty:

    st.info("No sales records match the selected filters.")

else:

    # Sales trends
    st.subheader("Sales Trends")

    trend_type = st.selectbox(
        "Sales period",
        ["Monthly", "Daily"]
    )

    trend_data = filtered_df.copy()

    if trend_type == "Monthly":
        trend_data["period"] = (
            trend_data["order_date"].dt.to_period("M").astype(str)
        )
    else:
        trend_data["period"] = (
            trend_data["order_date"].dt.strftime("%Y-%m-%d")
        )

    trend_data = (
        trend_data.groupby("period", as_index=False)["total_amount"]
        .sum()
    )

    fig = px.line(
        trend_data,
        x="period",
        y="total_amount",
        markers=True,
        labels={
            "period": "Date",
            "total_amount": "Revenue (₹)"
        }
    )

    fig.update_traces(
        line=dict(color="#f2aa4c", width=3),
        marker=dict(size=8)
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#101820",
        plot_bgcolor="#101820"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")


    # Product and customer analysis
    left, right = st.columns(2)

    with left:

        st.subheader("Revenue by Product")

        product_sales = (
            filtered_df.groupby("product_id", as_index=False)
            ["total_amount"]
            .sum()
            .sort_values("total_amount", ascending=False)
            .head(10)
        )

        fig = px.bar(
            product_sales,
            x="product_id",
            y="total_amount",
            labels={
                "product_id": "Product",
                "total_amount": "Revenue (₹)"
            }
        )

        fig.update_traces(marker_color="#f2aa4c")

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#101820",
            plot_bgcolor="#101820"
        )

        st.plotly_chart(fig, use_container_width=True)


    with right:

        st.subheader("Top 10 Customers")

        customer_sales = (
            filtered_df.groupby("customer_id", as_index=False)
            ["total_amount"]
            .sum()
            .sort_values("total_amount", ascending=False)
            .head(10)
        )

        fig = px.bar(
            customer_sales,
            x="customer_id",
            y="total_amount",
            labels={
                "customer_id": "Customer",
                "total_amount": "Revenue (₹)"
            }
        )

        fig.update_traces(marker_color="#f2aa4c")

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#101820",
            plot_bgcolor="#101820"
        )

        st.plotly_chart(fig, use_container_width=True)


    st.markdown("---")


    # Sales records
    st.subheader("Sales Records")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )


    # Download filtered records
    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download Filtered Sales",
        data=csv_data,
        file_name="sales_data.csv",
        mime="text/csv"
    )
