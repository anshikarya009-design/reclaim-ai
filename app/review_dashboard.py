
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data" / "processed"
    / "review_intelligence.csv"
)

st.set_page_config(
    page_title="RECLAIM AI | Review Intelligence",
    page_icon="⭐",
    layout="wide"
)


# ==========================================
# 2. LOAD DATA
# ==========================================

@st.cache_data
def load_reviews():

    reviews = pd.read_csv(DATA_FILE)

    reviews["review_score"] = pd.to_numeric(
        reviews["review_score"],
        errors="coerce"
    )

    return reviews


try:

    reviews = load_reviews()

except FileNotFoundError:

    st.error("Review intelligence dataset not found.")
    st.info("Run: python -m ml.review_intelligence")
    st.stop()


# ==========================================
# 3. DASHBOARD HEADER
# ==========================================

st.title("⭐ RECLAIM AI")
st.subheader("Customer Review Intelligence")

st.write(
    "Understand customer satisfaction, discover complaint "
    "patterns and identify areas requiring investigation."
)

st.caption("Review Intelligence | Olist Historical Dataset")

st.divider()


# ==========================================
# 4. KEY METRICS
# ==========================================

total_reviews = reviews["review_id"].nunique()

average_rating = reviews["review_score"].mean()

negative_reviews = reviews[
    reviews["sentiment"] == "Negative"
]

negative_count = negative_reviews["review_id"].nunique()

negative_percentage = (
    negative_count / total_reviews * 100
    if total_reviews else 0
)

col1, col2, col3 = st.columns(3)

col1.metric("Total Reviews", f"{total_reviews:,}")

col2.metric(
    "Average Rating",
    f"{average_rating:.2f}/5"
)

col3.metric(
    "Negative Review Rate",
    f"{negative_percentage:.2f}%"
)


st.divider()


# ==========================================
# 5. SENTIMENT DISTRIBUTION
# ==========================================

st.subheader("1. Customer Sentiment Distribution")

sentiment_counts = (
    reviews["sentiment"]
    .value_counts()
    .reset_index()
)

sentiment_counts.columns = [
    "Sentiment",
    "Count"
]

if not sentiment_counts.empty:

    sentiment_chart = px.pie(
        sentiment_counts,
        names="Sentiment",
        values="Count",
        title="Customer Sentiment Distribution",
        hole=0.45
    )

    st.plotly_chart(
        sentiment_chart,
        use_container_width=True
    )


# ==========================================
# 6. REVIEW SCORE DISTRIBUTION
# ==========================================

st.subheader("2. Review Score Analysis")

score_counts = (
    reviews["review_score"]
    .value_counts()
    .sort_index()
    .reset_index()
)

score_counts.columns = [
    "Review Score",
    "Number of Reviews"
]

score_chart = px.bar(
    score_counts,
    x="Review Score",
    y="Number of Reviews",
    text="Number of Reviews",
    title="Distribution of Customer Ratings"
)

st.plotly_chart(
    score_chart,
    use_container_width=True
)


# ==========================================
# 7. COMPLAINT CATEGORY ANALYSIS
# ==========================================

st.subheader("3. Complaint Category Analysis")

topic_data = reviews[
    reviews["complaint_category"] != "No Written Review"
].copy()

topic_counts = (
    topic_data["complaint_category"]
    .str.split(", ")
    .explode()
    .value_counts()
    .reset_index()
)

topic_counts.columns = [
    "Complaint Category",
    "Number of Reviews"
]

topic_counts = topic_counts[
    topic_counts["Complaint Category"] != "Other"
]

if not topic_counts.empty:

    topic_chart = px.bar(
        topic_counts,
        x="Number of Reviews",
        y="Complaint Category",
        orientation="h",
        text="Number of Reviews",
        title="Customer Complaint Topics"
    )

    topic_chart.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        topic_chart,
        use_container_width=True
    )

else:

    st.info("No complaint categories identified.")


# ==========================================
# 8. NEGATIVE REVIEW ANALYSIS
# ==========================================

st.subheader("4. Negative Customer Reviews")

negative_data = negative_reviews[
    [
        "review_score",
        "clean_review",
        "complaint_category"
    ]
].copy()

negative_data = negative_data[
    negative_data["clean_review"].notna()
    & (negative_data["clean_review"] != "")
]

st.dataframe(
    negative_data.head(100),
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 9. BUSINESS INSIGHTS
# ==========================================

st.subheader("5. Business Insights")

if not topic_counts.empty:

    top_complaint = topic_counts.iloc[0]["Complaint Category"]

    st.info(
        f"Most frequently identified complaint topic: "
        f"{top_complaint}."
    )

st.info(
    f"Negative review percentage: {negative_percentage:.2f}%."
)

st.info(
    f"Average customer rating: {average_rating:.2f}/5."
)


# ==========================================
# 10. DATA DISCLAIMER
# ==========================================

st.divider()

st.caption(
    """
    Data source: Brazilian E-Commerce Public Dataset by Olist.

    Sentiment is derived from review star ratings.
    Complaint categories are identified using keyword matching.

    These classifications are preliminary indicators, not
    verified root causes or advanced NLP predictions.
    """
)

st.success("Review Intelligence Dashboard is running!")
