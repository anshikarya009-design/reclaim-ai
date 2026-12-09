
from pathlib import Path
import json
import pandas as pd


# =========================================================
# 1. PROJECT PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data" / "processed" / "review_intelligence.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# =========================================================
# 2. LOAD REVIEW DATA
# =========================================================

def load_reviews():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Review intelligence file not found: {DATA_PATH}"
        )

    data = pd.read_csv(DATA_PATH)

    if data.empty:
        raise ValueError("Review intelligence dataset is empty.")

    print("\nReview dataset loaded successfully.")
    print("Total records:", len(data))
    print("Available columns:", list(data.columns))

    return data


# =========================================================
# 3. DETECT DATA COLUMNS
# =========================================================

def find_column(data, possible_names):

    for name in possible_names:
        if name in data.columns:
            return name

    return None


# =========================================================
# 4. INVESTIGATION TOOLS
# =========================================================

def inspect_review_summary(data):
    """Tool 1: Collect overall review statistics."""

    score_col = find_column(
        data,
        ["review_score", "score", "rating"]
    )

    sentiment_col = find_column(
        data,
        ["sentiment", "review_sentiment"]
    )

    category_col = find_column(
        data,
        ["review_category", "category", "complaint_category"]
    )

    summary = {
        "total_reviews": int(len(data)),
        "average_rating": None,
        "negative_reviews": 0,
        "negative_review_percentage": 0,
        "categories_available": category_col is not None,
    }

    if score_col:
        scores = pd.to_numeric(data[score_col], errors="coerce")
        summary["average_rating"] = (
            round(float(scores.mean()), 2)
            if scores.notna().any()
            else None
        )

    if sentiment_col:
        sentiment = data[sentiment_col].astype(str).str.lower()
        negative_count = int(sentiment.eq("negative").sum())

    elif score_col:
        scores = pd.to_numeric(data[score_col], errors="coerce")
        negative_count = int((scores <= 2).sum())

    else:
        negative_count = 0

    summary["negative_reviews"] = negative_count
    summary["negative_review_percentage"] = round(
        negative_count / len(data) * 100, 2
    )

    return summary


def investigate_sentiment(data):
    """Tool 2: Analyze positive, neutral and negative reviews."""

    sentiment_col = find_column(
        data,
        ["sentiment", "review_sentiment"]
    )

    if sentiment_col:
        counts = (
            data[sentiment_col]
            .fillna("Unknown")
            .astype(str)
            .str.title()
            .value_counts()
            .to_dict()
        )

        return {
            "source": "Existing sentiment column",
            "distribution": {
                str(key): int(value)
                for key, value in counts.items()
            },
        }

    score_col = find_column(
        data,
        ["review_score", "score", "rating"]
    )

    if score_col:
        scores = pd.to_numeric(data[score_col], errors="coerce")

        counts = {
            "Negative": int((scores <= 2).sum()),
            "Neutral": int((scores == 3).sum()),
            "Positive": int((scores >= 4).sum()),
        }

        return {
            "source": "Sentiment derived from review rating",
            "distribution": counts,
        }

    return {
        "source": "Not available",
        "distribution": {},
    }


def investigate_complaints(data):
    """Tool 3: Identify the most frequent complaint categories."""

    category_col = find_column(
        data,
        ["review_category", "category", "complaint_category"]
    )

    if not category_col:
        return {
            "available": False,
            "categories": {},
        }

    counts = (
        data[category_col]
        .fillna("Unclassified")
        .astype(str)
        .value_counts()
    )

    return {
        "available": True,
        "categories": {
            str(key): int(value)
            for key, value in counts.items()
        },
    }


def inspect_negative_reviews(data):
    """Tool 4: Retrieve examples of negative customer reviews."""

    sentiment_col = find_column(
        data,
        ["sentiment", "review_sentiment"]
    )

    score_col = find_column(
        data,
        ["review_score", "score", "rating"]
    )

    if sentiment_col:
        mask = (
            data[sentiment_col]
            .fillna("")
            .astype(str)
            .str.lower()
            .eq("negative")
        )

    elif score_col:
        scores = pd.to_numeric(data[score_col], errors="coerce")
        mask = scores <= 2

    else:
        return {
            "available": False,
            "examples": [],
        }

    negative_data = data[mask].copy()

    comment_col = find_column(
        data,
        [
            "review_comment_message",
            "review_comment",
            "comment",
            "review_text",
        ]
    )

    category_col = find_column(
        data,
        ["review_category", "category", "complaint_category"]
    )

    examples = []

    for _, row in negative_data.head(10).iterrows():

        examples.append({
            "review": (
                str(row[comment_col])
                if comment_col and pd.notna(row[comment_col])
                else "No written comment"
            ),
            "category": (
                str(row[category_col])
                if category_col and pd.notna(row[category_col])
                else "Unclassified"
            ),
            "rating": (
                str(row[score_col])
                if score_col and pd.notna(row[score_col])
                else "Not available"
            ),
        })

    return {
        "available": True,
        "negative_review_count": int(len(negative_data)),
        "examples": examples,
    }


# =========================================================
# 5. RECOMMENDATION ENGINE
# =========================================================

def generate_recommendations(complaints, sentiment):

    recommendations = []

    categories = complaints.get("categories", {})

    if categories:

        for category, count in categories.items():

            category_lower = category.lower()

            if "delivery" in category_lower:
                action = (
                    "Improve delivery tracking, logistics coordination "
                    "and delivery-time communication."
                )

            elif "quality" in category_lower:
                action = (
                    "Review product quality checks and supplier "
                    "quality-control procedures."
                )

            elif "description" in category_lower:
                action = (
                    "Improve product descriptions, specifications "
                    "and product images."
                )

            elif "packaging" in category_lower:
                action = (
                    "Review packaging materials and handling procedures."
                )

            elif "service" in category_lower:
                action = (
                    "Improve customer-support response time and "
                    "complaint resolution."
                )

            else:
                action = (
                    "Investigate this complaint category and collect "
                    "more detailed customer feedback."
                )

            recommendations.append({
                "complaint_category": category,
                "review_count": count,
                "recommended_action": action,
            })

    if not recommendations:
        recommendations.append({
            "complaint_category": "Insufficient category data",
            "review_count": 0,
            "recommended_action": (
                "Improve review classification before selecting "
                "category-specific actions."
            ),
        })

    distribution = sentiment.get("distribution", {})
    total = sum(distribution.values())

    if total > 0:
        negative = distribution.get("Negative", 0)
        negative_rate = negative / total * 100

        if negative_rate >= 30:
            recommendations.append({
                "complaint_category": "Overall negative sentiment",
                "review_count": negative,
                "recommended_action": (
                    "Prioritize investigation of negative customer "
                    "experiences and track improvements over time."
                ),
            })

    recommendations.append({
        "complaint_category": "Measurement",
        "review_count": 0,
        "recommended_action": (
            "Monitor complaint rates and customer ratings after "
            "implementing changes."
        ),
    })

    return recommendations


# =========================================================
# 6. REVIEW INTELLIGENCE AGENT
# =========================================================

class ReviewIntelligenceAgent:

    def __init__(self, data):
        self.data = data
        self.tool_log = []

    def use_tool(self, name, function, *args):

        print(f"Agent is using tool: {name}")
        self.tool_log.append(name)

        return function(*args)

    def investigate(self):

        self.tool_log = []

        print("\nReview Intelligence Agent started.")

        summary = self.use_tool(
            "inspect_review_summary",
            inspect_review_summary,
            self.data
        )

        sentiment = self.use_tool(
            "investigate_sentiment",
            investigate_sentiment,
            self.data
        )

        complaints = self.use_tool(
            "investigate_complaints",
            investigate_complaints,
            self.data
        )

        negative_reviews = self.use_tool(
            "inspect_negative_reviews",
            inspect_negative_reviews,
            self.data
        )

        recommendations = self.use_tool(
            "generate_recommendations",
            generate_recommendations,
            complaints,
            sentiment
        )

        return {
            "summary": summary,
            "sentiment_analysis": sentiment,
            "complaint_analysis": complaints,
            "negative_review_analysis": negative_reviews,
            "recommendations": recommendations,
            "tools_used": self.tool_log.copy(),
            "data_limitation": (
                "Sentiment is based on the existing review-intelligence "
                "dataset. In this project version, sentiment is rating-based "
                "and complaint categories use keyword rules, not advanced "
                "NLP or an LLM."
            ),
        }


# =========================================================
# 7. DISPLAY REPORT
# =========================================================

def display_report(report):

    print("\n" + "=" * 60)
    print("          REVIEW INTELLIGENCE REPORT")
    print("=" * 60)

    summary = report["summary"]

    print("\nOVERALL REVIEW SUMMARY")
    print("Total Reviews:", summary["total_reviews"])
    print("Average Rating:", summary["average_rating"])
    print("Negative Reviews:", summary["negative_reviews"])
    print(
        "Negative Review Rate:",
        str(summary["negative_review_percentage"]) + "%"
    )

    print("\nSENTIMENT DISTRIBUTION")

    for sentiment, count in report["sentiment_analysis"][
        "distribution"
    ].items():
        print(f"{sentiment}: {count}")

    print("\nCOMPLAINT CATEGORIES")

    for category, count in report["complaint_analysis"][
        "categories"
    ].items():
        print(f"{category}: {count}")

    print("\nRECOMMENDED ACTIONS")

    for item in report["recommendations"]:
        print("-", item["complaint_category"])
        print("  Reviews:", item["review_count"])
        print("  Action:", item["recommended_action"])

    print("\nSAMPLE NEGATIVE REVIEWS")

    for item in report["negative_review_analysis"]["examples"]:
        print("- Rating:", item["rating"])
        print("  Category:", item["category"])
        print("  Review:", item["review"][:200])

    print("\nTOOLS USED")

    for tool in report["tools_used"]:
        print("-", tool)

    print("\nDATA LIMITATION")
    print(report["data_limitation"])

    print("\n" + "=" * 60)


# =========================================================
# 8. SAVE REPORT
# =========================================================

def save_report(report):

    json_path = OUTPUT_DIR / "review_intelligence_investigation.json"
    csv_path = OUTPUT_DIR / "review_intelligence_investigation.csv"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    rows = []

    for item in report["recommendations"]:
        rows.append({
            "complaint_category": item["complaint_category"],
            "review_count": item["review_count"],
            "recommended_action": item["recommended_action"],
        })

    pd.DataFrame(rows).to_csv(csv_path, index=False)

    print("\nInvestigation reports saved successfully!")
    print("JSON:", json_path)
    print("CSV:", csv_path)


# =========================================================
# 9. MAIN PROGRAM
# =========================================================

def main():

    print("=" * 60)
    print("          RECLAIM AI - REVIEW INTELLIGENCE AGENT")
    print("=" * 60)

    data = load_reviews()

    agent = ReviewIntelligenceAgent(data)

    report = agent.investigate()

    display_report(report)

    save_report(report)


if __name__ == "__main__":
    main()
