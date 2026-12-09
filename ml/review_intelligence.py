
from pathlib import Path

import pandas as pd
import re
import unicodedata


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data" / "raw"
    / "olist_order_reviews_dataset.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "review_intelligence.csv"


# ==========================================
# 2. LOAD CUSTOMER REVIEWS
# ==========================================

reviews = pd.read_csv(INPUT_FILE)

print("\nCUSTOMER REVIEWS LOADED")
print("Total reviews:", len(reviews))


# ==========================================
# 3. CLEAN REVIEW TEXT
# ==========================================

def clean_text(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()

    text = unicodedata.normalize("NFKD", text)
    text = "".join(
        character for character in text
        if not unicodedata.combining(character)
    )

    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


reviews["clean_review"] = (
    reviews["review_comment_message"]
    .apply(clean_text)
)


# ==========================================
# 4. DEFINE COMPLAINT CATEGORIES
# ==========================================

complaint_keywords = {

    "Delivery Issues": [
        "delivery", "delivered", "late", "delay",
        "shipping", "entrega", "atraso", "prazo"
    ],

    "Product Quality": [
        "quality", "broken", "damaged", "defective",
        "bad product", "qualidade", "quebrado",
        "defeito", "danificado"
    ],

    "Product Description": [
        "different", "wrong", "description",
        "not as described", "size", "color",
        "diferente", "descricao", "tamanho",
        "cor", "errado"
    ],

    "Packaging Issues": [
        "packaging", "package", "box", "packed",
        "embalagem", "caixa", "pacote"
    ],

    "Customer Service": [
        "support", "service", "seller", "refund",
        "atendimento", "suporte", "reembolso",
        "vendedor"
    ]
}


# ==========================================
# 5. IDENTIFY REVIEW TOPICS
# ==========================================

def identify_topic(text):

    if not text:
        return "No Written Review"

    matched_topics = []

    for topic, keywords in complaint_keywords.items():

        if any(keyword in text for keyword in keywords):
            matched_topics.append(topic)

    if matched_topics:
        return ", ".join(matched_topics)

    return "Other"


reviews["complaint_category"] = (
    reviews["clean_review"].apply(identify_topic)
)


# ==========================================
# 6. CLASSIFY SENTIMENT USING REVIEW SCORE
# ==========================================

def classify_sentiment(score):

    if pd.isna(score):
        return "Unknown"

    if score <= 2:
        return "Negative"

    elif score == 3:
        return "Neutral"

    return "Positive"


reviews["sentiment"] = (
    reviews["review_score"].apply(classify_sentiment)
)


# ==========================================
# 7. CREATE REVIEW SUMMARY
# ==========================================

sentiment_summary = (
    reviews["sentiment"]
    .value_counts()
)

topic_summary = (
    reviews["complaint_category"]
    .value_counts()
)


print("\nSENTIMENT SUMMARY")
print(sentiment_summary)

print("\nCOMPLAINT CATEGORY SUMMARY")
print(topic_summary)


# ==========================================
# 8. SAVE RESULTS
# ==========================================

reviews.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nReview intelligence saved at:")
print(OUTPUT_FILE)

print("\nDAY 17 COMPLETED SUCCESSFULLY!")
