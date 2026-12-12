
from pathlib import Path
import sys

import pandas as pd
import streamlit as st
import plotly.express as px


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from database.db_connection import test_connection, load_table


st.set_page_config(
    page_title="RECLAIM AI | E-Commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# 2. GLOBAL BLUE-WHITE THEME
# ==========================================================

st.markdown(
    """
    <style>

    :root {
        --navy: #142D52;
        --blue: #2878C8;
        --light-blue: #EAF2FC;
        --page-bg: #F3F6FB;
        --white: #FFFFFF;
        --dark-text: #172033;
        --muted-text: #526078;
        --border: #DCE5F0;
    }

    [data-testid="stAppViewContainer"] {
        background-color: var(--page-bg) !important;
        color: var(--dark-text) !important;
    }

    [data-testid="stMain"] {
        background-color: var(--page-bg) !important;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.8rem;
        padding-bottom: 2.5rem;
    }

    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4,
    .stApp h5 {
        color: var(--navy) !important;
        font-weight: 750 !important;
    }

    .stApp p,
    .stApp li,
    .stApp label {
        color: var(--dark-text);
    }

    /* HERO HEADER */

    .hero {
        background: linear-gradient(
            120deg,
            #102442,
            #174B83,
            #2878C8
        );
        padding: 28px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        box-shadow: 0 5px 18px rgba(20, 45, 82, 0.13);
    }

    .hero h1 {
        color: #FFFFFF !important;
        font-size: 2.25rem;
        font-weight: 800 !important;
        margin-bottom: 7px;
    }

    .hero p {
        color: #EAF2FC !important;
        font-size: 1rem;
        margin-bottom: 0;
    }

    /* SIDEBAR */

    [data-testid="stSidebar"] {
        background: #142D52 !important;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] input {
        color: #172033 !important;
        background-color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] {
        background-color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #172033 !important;
    }

    [data-testid="stSidebar"] button {
        color: #FFFFFF !important;
    }

    /* KPI CARDS */

    div[data-testid="stMetric"] {
        background: #FFFFFF !important;
        border: 1px solid #DCE5F0;
        border-radius: 14px;
        padding: 19px;
        min-height: 125px;
        box-shadow: 0 3px 10px rgba(20, 45, 82, 0.05);
    }

    div[data-testid="stMetricLabel"] {
        color: #526078 !important;
        font-weight: 600 !important;
    }

    div[data-testid="stMetricValue"] {
        color: #142D52 !important;
        font-weight: 750 !important;
    }

    div[data-testid="stMetricDelta"] {
        color: #2878C8 !important;
    }

    /* TABS */

    button[data-baseweb="tab"] {
        color: #34435C !important;
        font-weight: 700 !important;
        font-size: 14px !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #174EA6 !important;
    }

    /* CAPTIONS AND TEXT */

    [data-testid="stCaptionContainer"] {
        color: #526078 !important;
    }

    [data-testid="stMarkdownContainer"] {
        color: #172033;
    }

    /* TABLES */

    [data-testid="stDataFrame"] {
        background: #FFFFFF !important;
        border: 1px solid #DCE5F0;
        border-radius: 12px;
    }

    /* ALERTS */

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* White text for dark information bars */

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] strong,
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
        color: #FFFFFF !important;
    }

    /* DIVIDERS */

    hr {
        border-color: #DCE5F0 !important;
    }

    /* BUTTONS */

    .stButton button {
        background: #174B83 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px;
        font-weight: 650;
    }

    .stButton button:hover {
        background: #2878C8 !important;
        color: #FFFFFF !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# 3. HEADER
# ==========================================================

st.markdown(
    """
    <div class="hero">
        <h1>RECLAIM AI</h1>
        <p>
            E-Commerce Business Intelligence
            & Performance Analytics
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# 4. DATABASE CONNECTION
# ==========================================================

connection_ok, connection_info = test_connection()

if not connection_ok:
    st.error("PostgreSQL connection failed.")
    st.code(str(connection_info))
    st.stop()


@st.cache_data(ttl=300)
def load_data():

    orders = load_table("orders")
    items = load_table("order_items")
    products = load_table("products")
    reviews = load_table("reviews")
    customers = load_table("customers")

    date_columns = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for column in date_columns:
        if column in orders.columns:
            orders[column] = pd.to_datetime(
                orders[column],
                errors="coerce"
            )

    translation_file = (
        RAW_DIR / "product_category_name_translation.csv"
    )

    if translation_file.exists():

        translation = pd.read_csv(translation_file)

        if "product_category_name_english" in products.columns:
            products = products.drop(
                columns=["product_category_name_english"]
            )

        products = products.merge(
            translation,
            on="product_category_name",
            how="left"
        )

        products["category_display"] = (
            products["product_category_name_english"]
            .fillna(products["product_category_name"])
            .fillna("Unknown")
        )

    else:

        products["category_display"] = (
            products["product_category_name"]
            .fillna("Unknown")
        )

    return orders, items, products, reviews, customers


try:
    orders, items, products, reviews, customers = load_data()

except Exception as error:
    st.error("Unable to load dashboard data.")
    st.exception(error)
    st.stop()


st.caption(
    f"Database: {connection_info} | "
    "Source: Brazilian E-Commerce Public Dataset by Olist"
)


# ==========================================================
# 5. SIDEBAR FILTERS
# ==========================================================

st.sidebar.title("Dashboard Controls")
st.sidebar.caption("Filter historical e-commerce data.")

valid_dates = orders["order_purchase_timestamp"].dropna()

if valid_dates.empty:
    st.error("No valid purchase dates are available.")
    st.stop()

minimum_date = valid_dates.min().date()
maximum_date = valid_dates.max().date()

st.sidebar.subheader("Purchase Period")

selected_dates = st.sidebar.date_input(
    "Select date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date
)

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

start_timestamp = pd.Timestamp(start_date)
end_timestamp = (
    pd.Timestamp(end_date) + pd.Timedelta(days=1)
)

filtered_orders = orders[
    (orders["order_purchase_timestamp"] >= start_timestamp)
    &
    (orders["order_purchase_timestamp"] < end_timestamp)
].copy()

filtered_order_ids = filtered_orders["order_id"].unique()

filtered_items = items[
    items["order_id"].isin(filtered_order_ids)
].copy()

filtered_reviews = reviews[
    reviews["order_id"].isin(filtered_order_ids)
].copy()

order_items = filtered_items.merge(
    filtered_orders[
        [
            "order_id",
            "order_status",
            "order_purchase_timestamp"
        ]
    ],
    on="order_id",
    how="left"
)

delivered_orders = filtered_orders[
    filtered_orders["order_status"] == "delivered"
].copy()

delivered_items = order_items[
    order_items["order_status"] == "delivered"
].copy()

category_data = delivered_items.merge(
    products[["product_id", "category_display"]],
    on="product_id",
    how="left"
)

category_data["category_display"] = (
    category_data["category_display"].fillna("Unknown")
)

available_categories = sorted(
    category_data["category_display"].dropna().unique().tolist()
)

st.sidebar.subheader("Product Category")

selected_category = st.sidebar.selectbox(
    "Choose category",
    ["All Categories"] + available_categories
)

if selected_category != "All Categories":

    selected_category_data = category_data[
        category_data["category_display"] == selected_category
    ].copy()

else:

    selected_category_data = category_data.copy()


# ==========================================================
# 6. BUSINESS METRICS
# ==========================================================

total_orders = filtered_orders["order_id"].nunique()

filtered_customer_data = filtered_orders[
    ["customer_id"]
].merge(
    customers[["customer_id", "customer_unique_id"]],
    on="customer_id",
    how="left"
)

total_customers = (
    filtered_customer_data["customer_unique_id"].nunique()
)

delivered_count = delivered_orders["order_id"].nunique()

delivered_sales = delivered_items["price"].sum()

average_order_value = (
    delivered_sales / delivered_count
    if delivered_count else 0
)

total_reviews = filtered_reviews["review_id"].nunique()

average_rating = (
    filtered_reviews["review_score"].mean()
    if total_reviews else 0
)

low_reviews = filtered_reviews[
    filtered_reviews["review_score"] <= 2
]

low_review_count = low_reviews["review_id"].nunique()

low_review_rate = (
    low_review_count / total_reviews * 100
    if total_reviews else 0
)

status_counts = filtered_orders["order_status"].value_counts()

review_counts = (
    filtered_reviews["review_score"]
    .value_counts()
    .sort_index()
)

category_sales = (
    selected_category_data
    .groupby("category_display")["price"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)


# ==========================================================
# 7. DELIVERY CALCULATIONS
# ==========================================================

delivered_orders["delivery_delay_days"] = (
    delivered_orders["order_delivered_customer_date"]
    - delivered_orders["order_estimated_delivery_date"]
).dt.days

valid_delivery = delivered_orders.dropna(
    subset=["delivery_delay_days"]
).copy()

late_orders = valid_delivery[
    valid_delivery["delivery_delay_days"] > 0
]

late_delivery_rate = (
    len(late_orders) / len(valid_delivery) * 100
    if len(valid_delivery) else 0
)

average_lateness = (
    late_orders["delivery_delay_days"].mean()
    if not late_orders.empty else 0
)

average_delivery_difference = (
    valid_delivery["delivery_delay_days"].mean()
    if not valid_delivery.empty else 0
)


# ==========================================================
# 8. MONTHLY TRENDS
# ==========================================================

monthly_orders = filtered_orders.copy()

monthly_orders["month"] = (
    monthly_orders["order_purchase_timestamp"]
    .dt.to_period("M")
    .astype(str)
)

monthly_order_counts = (
    monthly_orders
    .groupby("month")["order_id"]
    .nunique()
    .reset_index(name="Total Orders")
)

monthly_sales_data = delivered_items.copy()

monthly_sales_data["month"] = (
    monthly_sales_data["order_purchase_timestamp"]
    .dt.to_period("M")
    .astype(str)
)

monthly_sales = (
    monthly_sales_data
    .groupby("month")["price"]
    .sum()
    .reset_index(name="Delivered Item Value (BRL)")
)


# ==========================================================
# 9. CHART STYLING
# ==========================================================

def style_chart(fig, height=390):

    fig.update_layout(
        template="plotly_white",
        title=None,
        height=height,
        margin=dict(
            l=45,
            r=85,
            t=35,
            b=70
        ),
        font=dict(
            family="Arial",
            size=13,
            color="#172033"
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        hoverlabel=dict(
            bgcolor="#142D52",
            font=dict(
                color="#FFFFFF",
                size=13
            )
        ),
        legend=dict(
            font=dict(
                color="#172033",
                size=11
            )
        )
    )

    fig.update_xaxes(
        showgrid=False,
        tickfont=dict(
            size=11,
            color="#25324B"
        ),
        title_font=dict(
            size=12,
            color="#142D52"
        ),
        automargin=True
    )

    fig.update_yaxes(
        gridcolor="#E5EAF2",
        tickfont=dict(
            size=11,
            color="#25324B"
        ),
        title_font=dict(
            size=12,
            color="#142D52"
        ),
        automargin=True
    )

    return fig


def style_dark_chart_text(fig):
    """
    Improve text contrast on charts that render with dark plot areas.
    This changes text colors only; it does not change chart backgrounds,
    chart types, data, or calculations.
    """

    fig.update_layout(
        font=dict(
            family="Arial",
            size=13,
            color="#FFFFFF"
        ),
        legend=dict(
            font=dict(
                size=11,
                color="#FFFFFF"
            )
        )
    )

    fig.update_xaxes(
        tickfont=dict(size=11, color="#FFFFFF"),
        title_font=dict(size=12, color="#FFFFFF")
    )

    fig.update_yaxes(
        tickfont=dict(size=11, color="#FFFFFF"),
        title_font=dict(size=12, color="#FFFFFF")
    )

    fig.update_annotations(font=dict(color="#FFFFFF"))
    fig.update_traces(textfont=dict(color="#FFFFFF"))

    return fig


# ==========================================================
# 10. FOUR DASHBOARD TABS
# ==========================================================

overview_tab, product_tab, delivery_tab, notes_tab = st.tabs(
    [
        "📌 Business Overview",
        "🛍️ Products & Reviews",
        "🚚 Delivery & Trends",
        "ℹ️ Data Notes"
    ]
)


# ==========================================================
# TAB 1 — BUSINESS OVERVIEW
# ==========================================================

with overview_tab:

    st.subheader("Business Performance")

    st.caption(
        f"Purchase period: {start_date:%d %b %Y} "
        f"to {end_date:%d %b %Y}"
    )

    kpi1, kpi2, kpi3 = st.columns(3)

    kpi1.metric("Total Orders", f"{total_orders:,}")
    kpi2.metric("Unique Customers", f"{total_customers:,}")
    kpi3.metric("Delivered Orders", f"{delivered_count:,}")

    kpi4, kpi5, kpi6 = st.columns(3)

    kpi4.metric(
        "Delivered Item Value",
        f"R$ {delivered_sales:,.2f}"
    )

    kpi5.metric(
        "Average Order Value",
        f"R$ {average_order_value:,.2f}"
    )

    kpi6.metric(
        "Average Review Score",
        f"{average_rating:.2f}/5"
    )

    st.divider()

    chart1, chart2 = st.columns(2)

    # ORDER STATUS

    with chart1:

        st.markdown("### Order Status")

        if not status_counts.empty:

            status_chart = px.pie(
                names=status_counts.index,
                values=status_counts.values,
                hole=0.55
            )

            status_chart.update_traces(
                textposition="inside",
                textinfo="percent",
                textfont=dict(
                    size=12,
                    color="#FFFFFF"
                ),
                insidetextorientation="auto",
                hovertemplate=(
                    "%{label}<br>"
                    "%{value:,} orders (%{percent})"
                    "<extra></extra>"
                )
            )

            status_chart.update_layout(
                title=None,
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=-0.12,
                    xanchor="center",
                    x=0.5,
                    font=dict(
                        size=10,
                        color="#172033"
                    )
                ),
                margin=dict(
                    l=15,
                    r=15,
                    t=20,
                    b=95
                ),
                height=410,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF"
            )

            st.plotly_chart(
                status_chart,
                use_container_width=True
            )

        else:
            st.info("No order status data available.")

    # CATEGORY VALUE

    with chart2:

        st.markdown("### Product Category Value")

        if not category_sales.empty:

            category_chart = px.bar(
                x=category_sales.values,
                y=category_sales.index,
                orientation="h",
                labels={
                    "x": "Delivered Item Value (BRL)",
                    "y": "Product Category"
                },
                text_auto=".2s"
            )

            category_chart.update_layout(
                title=None,
                showlegend=False,
                yaxis=dict(
                    categoryorder="total ascending",
                    automargin=True
                ),
                xaxis=dict(
                    title="Delivered Item Value (BRL)",
                    range=[0, category_sales.max() * 1.22]
                ),
                margin=dict(
                    l=35,
                    r=90,
                    t=25,
                    b=65
                ),
                height=410
            )

            category_chart.update_traces(
                textposition="outside",
                textfont=dict(
                    size=10,
                    color="#172033"
                ),
                cliponaxis=False
            )

            st.plotly_chart(
                style_dark_chart_text(category_chart),
                use_container_width=True
            )

        else:
            st.info("No category data available.")


# ==========================================================
# TAB 2 — PRODUCTS & REVIEWS
# ==========================================================

with product_tab:

    st.subheader("Product Performance & Customer Satisfaction")

    if selected_category != "All Categories":
        st.info(f"Category filter: {selected_category}")
    else:
        st.caption("Showing all product categories.")

    product_chart_col, review_chart_col = st.columns(2)

    # CATEGORY PERFORMANCE

    with product_chart_col:

        st.markdown("### Top Product Categories")

        if not category_sales.empty:

            product_chart = px.bar(
                x=category_sales.values,
                y=category_sales.index,
                orientation="h",
                labels={
                    "x": "Value (BRL)",
                    "y": "Category"
                },
                text_auto=".2s"
            )

            product_chart.update_layout(
                title=None,
                showlegend=False,
                yaxis=dict(
                    categoryorder="total ascending",
                    automargin=True
                ),
                xaxis=dict(
                    range=[0, category_sales.max() * 1.22]
                ),
                margin=dict(
                    l=35,
                    r=90,
                    t=25,
                    b=65
                ),
                height=420
            )

            product_chart.update_traces(
                textposition="outside",
                textfont=dict(
                    size=10,
                    color="#172033"
                ),
                cliponaxis=False
            )

            st.plotly_chart(
                style_dark_chart_text(product_chart),
                use_container_width=True
            )

        else:
            st.info("No product category data available.")

    # REVIEW DISTRIBUTION

    with review_chart_col:

        st.markdown("### Customer Review Distribution")

        if not review_counts.empty:

            review_chart = px.bar(
                x=review_counts.index.astype(str),
                y=review_counts.values,
                labels={
                    "x": "Review Score",
                    "y": "Number of Reviews"
                },
                text=review_counts.values
            )

            review_chart.update_layout(
                title=None,
                showlegend=False,
                margin=dict(
                    l=45,
                    r=35,
                    t=25,
                    b=55
                ),
                height=420
            )

            review_chart.update_traces(
                textposition="outside",
                textfont=dict(
                    size=10,
                    color="#172033"
                ),
                cliponaxis=False
            )

            st.plotly_chart(
                style_dark_chart_text(review_chart),
                use_container_width=True
            )

        else:
            st.info("No customer reviews available.")

    st.divider()

    st.markdown("### Customer Review KPIs")

    review_kpi1, review_kpi2, review_kpi3 = st.columns(3)

    review_kpi1.metric(
        "Total Reviews",
        f"{total_reviews:,}"
    )

    review_kpi2.metric(
        "Low-Rating Reviews",
        f"{low_review_count:,}"
    )

    review_kpi3.metric(
        "Low Review Rate",
        f"{low_review_rate:.2f}%"
    )

    st.divider()

    st.markdown("### Category Performance Table")

    if not category_sales.empty:

        category_table = (
            category_sales
            .rename("Delivered Item Value (BRL)")
            .reset_index()
        )

        category_table.columns = [
            "Product Category",
            "Delivered Item Value (BRL)"
        ]

        st.dataframe(
            category_table,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No category table data available.")


# ==========================================================
# TAB 3 — DELIVERY & TRENDS
# ==========================================================

with delivery_tab:

    st.subheader("Delivery Performance")

    delivery_kpi1, delivery_kpi2, delivery_kpi3 = st.columns(3)

    delivery_kpi1.metric(
        "Late Delivered Orders",
        f"{len(late_orders):,}"
    )

    delivery_kpi2.metric(
        "Late Delivery Rate",
        f"{late_delivery_rate:.2f}%"
    )

    delivery_kpi3.metric(
        "Average Lateness",
        f"{average_lateness:.2f} days"
    )

    st.caption(
        f"Average actual-minus-estimated delivery difference: "
        f"{average_delivery_difference:.2f} days."
    )

    st.divider()

    st.markdown("### Delivery Date Difference")

    if not valid_delivery.empty:

        delivery_chart = px.histogram(
            valid_delivery,
            x="delivery_delay_days",
            nbins=40,
            labels={
                "delivery_delay_days": "Days (Actual - Estimated)",
                "count": "Number of Orders"
            }
        )

        delivery_chart.update_layout(
            title=None,
            showlegend=False,
            margin=dict(
                l=45,
                r=35,
                t=25,
                b=60
            ),
            height=370
        )

        st.plotly_chart(
            style_chart(delivery_chart, 370),
            use_container_width=True
        )

    else:
        st.info("No valid delivery dates available.")

    st.divider()

    st.subheader("Monthly Business Trends")

    trend_col1, trend_col2 = st.columns(2)

    # MONTHLY ORDERS

    with trend_col1:

        st.markdown("### Monthly Order Volume")

        if not monthly_order_counts.empty:

            order_chart = px.line(
                monthly_order_counts,
                x="month",
                y="Total Orders",
                markers=True,
                labels={
                    "month": "Month",
                    "Total Orders": "Orders"
                }
            )

            order_chart.update_layout(
                title=None,
                margin=dict(
                    l=35,
                    r=30,
                    t=25,
                    b=85
                ),
                height=410
            )

            order_chart.update_xaxes(
                tickangle=-45,
                tickfont=dict(
                    size=9,
                    color="#25324B"
                )
            )

            order_chart.update_traces(
                line=dict(
                    color="#2878C8",
                    width=3
                ),
                marker=dict(
                    size=6,
                    color="#174B83"
                ),
                hovertemplate=(
                    "Month: %{x}<br>"
                    "Orders: %{y:,}"
                    "<extra></extra>"
                )
            )

            st.plotly_chart(
                style_dark_chart_text(order_chart),
                use_container_width=True
            )

        else:
            st.info("No monthly order data available.")

    # MONTHLY SALES

    with trend_col2:

        st.markdown("### Monthly Delivered Item Value")

        if not monthly_sales.empty:

            sales_chart = px.line(
                monthly_sales,
                x="month",
                y="Delivered Item Value (BRL)",
                markers=True,
                labels={
                    "month": "Month",
                    "Delivered Item Value (BRL)": "Value (BRL)"
                }
            )

            sales_chart.update_layout(
                title=None,
                margin=dict(
                    l=35,
                    r=30,
                    t=25,
                    b=85
                ),
                height=410
            )

            sales_chart.update_xaxes(
                tickangle=-45,
                tickfont=dict(
                    size=9,
                    color="#25324B"
                )
            )

            sales_chart.update_traces(
                line=dict(
                    color="#2878C8",
                    width=3
                ),
                marker=dict(
                    size=6,
                    color="#174B83"
                ),
                hovertemplate=(
                    "Month: %{x}<br>"
                    "Delivered item value: R$ %{y:,.2f}"
                    "<extra></extra>"
                )
            )

            st.plotly_chart(
                style_dark_chart_text(sales_chart),
                use_container_width=True
            )

        else:
            st.info("No monthly sales data available.")


# ==========================================================
# TAB 4 — DATA NOTES
# ==========================================================

with notes_tab:

    st.subheader("Business Insights")

    insight_col1, insight_col2 = st.columns(2)

    with insight_col1:

        if not category_sales.empty:

            top_category = category_sales.index[0]

            st.info(
                f"Highest-value category in the selected view: "
                f"{top_category}."
            )

        st.info(
            f"{late_delivery_rate:.2f}% of delivered orders "
            "with valid delivery dates arrived late."
        )

    with insight_col2:

        st.info(
            f"{low_review_rate:.2f}% of reviews have a rating "
            "of 1 or 2."
        )

        st.info(
            f"Average customer review score: {average_rating:.2f}/5."
        )

    st.divider()

    st.subheader("Data Source and Limitations")

    st.markdown(
        """
        **Data source:** Brazilian E-Commerce Public Dataset by Olist.

        **Database:** PostgreSQL database `reclaim_ai`.

        **Metric definitions:**

        - Delivered Item Value is the sum of item prices for delivered orders.
        - It is not net profit or total recognised revenue.
        - Average Order Value is delivered item value divided by delivered orders.
        - Late Delivery Rate uses delivered orders with valid actual and estimated dates.
        - Low Review Rate represents reviews with scores of 1 or 2.
        - The category filter changes category analysis, not the overall KPIs.

        **Important limitations:**

        - This dashboard analyses historical order data.
        - It does not measure verified product returns or cart abandonment.
        - Cart and return predictions are handled in separate project modules.
        - Scenario estimates elsewhere in RECLAIM AI are illustrative unless
          explicitly identified as measured results.
        """
    )

    st.divider()

    st.subheader("Dashboard Data Summary")

    summary = pd.DataFrame(
        {
            "Metric": [
                "Orders",
                "Unique Customers",
                "Delivered Orders",
                "Reviews",
                "Products in Selected Category View"
            ],
            "Value": [
                total_orders,
                total_customers,
                delivered_count,
                total_reviews,
                selected_category_data["product_id"].nunique()
            ]
        }
    )

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )


# ==========================================================
# 11. FOOTER
# ==========================================================

st.divider()

st.caption(
    "RECLAIM AI | E-Commerce Analytics | "
    "PostgreSQL Connected | Historical Business Intelligence"
)
