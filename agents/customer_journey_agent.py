
from pathlib import Path
import json
import pandas as pd

# =========================================================
# 1. PROJECT PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# =========================================================
# 2. LOAD DATA
# =========================================================

def load_data():
    """Load the Olist datasets required for journey investigation."""

    required_files = {
        "orders": "olist_orders_dataset.csv",
        "items": "olist_order_items_dataset.csv",
        "products": "olist_products_dataset.csv",
        "reviews": "olist_order_reviews_dataset.csv",
        "customers": "olist_customers_dataset.csv",
    }

    data = {}

    for key, filename in required_files.items():
        file_path = RAW_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing file: {file_path}\n"
                "Please check that the Olist CSV files are in data/raw."
            )

        data[key] = pd.read_csv(file_path)

    return data

# =========================================================
# 3. AGENT TOOLS
# Each function is a tool the agent can use.
# =========================================================

def inspect_order(order_id, data):
    """Tool 1: Retrieve the order and customer details."""

    orders = data["orders"]
    result = orders[orders["order_id"] == order_id]

    if result.empty:
        return None

    order = result.iloc[0]

    customer_id = order.get("customer_id")
    customer_rows = data["customers"][
        data["customers"]["customer_id"] == customer_id
    ]

    customer_unique_id = None

    if not customer_rows.empty:
        customer_unique_id = customer_rows.iloc[0].get(
            "customer_unique_id"
        )

    return {
        "order_id": order_id,
        "customer_id": customer_id,
        "customer_unique_id": customer_unique_id,
        "order_status": order.get("order_status"),
        "purchase_date": order.get("order_purchase_timestamp"),
        "approved_date": order.get("order_approved_at"),
        "carrier_date": order.get("order_delivered_carrier_date"),
        "delivered_date": order.get("order_delivered_customer_date"),
        "estimated_date": order.get("order_estimated_delivery_date"),
    }

def inspect_products(order_id, data):
    """Tool 2: Retrieve the products purchased in the order."""

    items = data["items"]
    products = data["products"]

    order_items = items[items["order_id"] == order_id].copy()

    if order_items.empty:
        return {
            "product_count": 0,
            "total_price": 0,
            "total_freight": 0,
            "categories": [],
        }

    merged = order_items.merge(
        products[["product_id", "product_category_name"]],
        on="product_id",
        how="left"
    )

    return {
        "product_count": int(len(merged)),
        "total_price": round(float(merged["price"].sum()), 2),
        "total_freight": round(
            float(merged["freight_value"].sum()), 2
        ),
        "categories": (
            merged["product_category_name"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        ),
    }

def inspect_delivery(order):
    """Tool 3: Check whether delivery was early, on time or late."""

    if not order:
        return {"delivery_status": "Order not found"}

    delivered = pd.to_datetime(
        order["delivered_date"], errors="coerce"
    )
    estimated = pd.to_datetime(
        order["estimated_date"], errors="coerce"
    )

    if pd.isna(delivered):
        return {
            "delivery_status": "Not delivered",
            "delay_days": None,
        }

    if pd.isna(estimated):
        return {
            "delivery_status": "Delivery date available; estimate missing",
            "delay_days": None,
        }

    delay_days = (delivered - estimated).days

    if delay_days > 0:
        status = "Late delivery"
    elif delay_days < 0:
        status = "Early delivery"
    else:
        status = "On-time delivery"

    return {
        "delivery_status": status,
        "delay_days": int(delay_days),
    }

def inspect_review(order_id, data):
    """Tool 4: Retrieve the customer's review."""

    reviews = data["reviews"]
    matching = reviews[reviews["order_id"] == order_id]

    if matching.empty:
        return {
            "review_found": False,
            "review_score": None,
            "review_comment": None,
        }

    review = matching.iloc[0]
    comment = review.get("review_comment_message")

    if pd.isna(comment):
        comment = ""

    return {
        "review_found": True,
        "review_score": (
            int(review["review_score"])
            if pd.notna(review.get("review_score"))
            else None
        ),
        "review_comment": str(comment),
    }

# =========================================================
# 4. CUSTOMER JOURNEY DETECTIVE AGENT
# =========================================================

class CustomerJourneyDetective:

    def __init__(self, data):
        self.data = data
        self.tool_log = []

    def use_tool(self, tool_name, tool_function, *args):
        """Run a tool and record that it was used."""

        self.tool_log.append(tool_name)
        print(f"Agent is using tool: {tool_name}")

        return tool_function(*args)

    def investigate(self, order_id):
        """Investigate one order using the available tools."""

        self.tool_log = []

        print("\nCustomer Journey Detective started.")
        print(f"Investigating order: {order_id}\n")

        # Gather evidence using four tools
        order = self.use_tool(
            "inspect_order",
            inspect_order,
            order_id,
            self.data
        )

        if order is None:
            return {
                "error": f"Order ID not found: {order_id}"
            }

        products = self.use_tool(
            "inspect_products",
            inspect_products,
            order_id,
            self.data
        )

        delivery = self.use_tool(
            "inspect_delivery",
            inspect_delivery,
            order
        )

        review = self.use_tool(
            "inspect_review",
            inspect_review,
            order_id,
            self.data
        )

        # Build a chronological timeline
        timeline = []

        timeline_fields = [
            ("Order placed", order["purchase_date"]),
            ("Payment approved", order["approved_date"]),
            ("Handed to carrier", order["carrier_date"]),
            ("Delivered to customer", order["delivered_date"]),
        ]

        for event_name, event_date in timeline_fields:
            if pd.notna(event_date):
                timeline.append({
                    "event": event_name,
                    "date": str(event_date),
                })

        # Generate evidence-based findings
        findings = []

        if order["order_status"] != "delivered":
            findings.append(
                f"Order status is {order['order_status']}."
            )

        if delivery["delivery_status"] == "Late delivery":
            findings.append(
                f"Delivery was {delivery['delay_days']} days late."
            )
        elif delivery["delivery_status"] == "Early delivery":
            findings.append(
                f"Delivery was {abs(delivery['delay_days'])} days early."
            )
        elif delivery["delivery_status"] == "On-time delivery":
            findings.append("Delivery was on time.")

        if review["review_score"] is not None:
            if review["review_score"] <= 2:
                findings.append(
                    "Customer gave a low review score."
                )
            elif review["review_score"] == 3:
                findings.append(
                    "Customer gave a neutral review score."
                )
            else:
                findings.append(
                    "Customer gave a positive review score."
                )

        if not review["review_found"]:
            findings.append("No customer review was found.")

        if not findings:
            findings.append(
                "No major issue was identified from the available data."
            )

        # Prepare the complete investigation report
        report = {
            "order_id": order_id,
            "customer_unique_id": order["customer_unique_id"],
            "order_status": order["order_status"],
            "journey_timeline": timeline,
            "products": products,
            "delivery_analysis": delivery,
            "review_analysis": review,
            "findings": findings,
            "tools_used": self.tool_log.copy(),
        }

        return report

# =========================================================
# 5. SAVE INVESTIGATION REPORT
# =========================================================

def save_report(report):

    if "error" in report:
        print("\nERROR:", report["error"])
        return

    json_path = OUTPUT_DIR / "customer_journey_report.json"
    csv_path = OUTPUT_DIR / "customer_journey_report.csv"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    flat_report = {
        "order_id": report["order_id"],
        "customer_unique_id": report["customer_unique_id"],
        "order_status": report["order_status"],
        "product_count": report["products"]["product_count"],
        "total_price": report["products"]["total_price"],
        "total_freight": report["products"]["total_freight"],
        "delivery_status": report["delivery_analysis"]["delivery_status"],
        "delay_days": report["delivery_analysis"].get("delay_days"),
        "review_score": report["review_analysis"]["review_score"],
        "findings": " | ".join(report["findings"]),
        "tools_used": ", ".join(report["tools_used"]),
    }

    pd.DataFrame([flat_report]).to_csv(csv_path, index=False)

    print("\nInvestigation report saved successfully!")
    print(f"JSON report: {json_path}")
    print(f"CSV report:  {csv_path}")

# =========================================================
# 6. DISPLAY REPORT
# =========================================================

def display_report(report):

    if "error" in report:
        print("\nERROR:", report["error"])
        return

    print("\n" + "=" * 55)
    print("       CUSTOMER JOURNEY INVESTIGATION REPORT")
    print("=" * 55)

    print("\nORDER DETAILS")
    print("Order ID:", report["order_id"])
    print("Order Status:", report["order_status"])
    print("Customer ID:", report["customer_unique_id"])

    print("\nJOURNEY TIMELINE")
    for event in report["journey_timeline"]:
        print(f"- {event['event']}: {event['date']}")

    print("\nPRODUCT DETAILS")
    print("Products:", report["products"]["product_count"])
    print("Total Price: R$", report["products"]["total_price"])
    print("Freight: R$", report["products"]["total_freight"])
    print("Categories:", report["products"]["categories"])

    print("\nDELIVERY ANALYSIS")
    print(
        "Delivery Status:",
        report["delivery_analysis"]["delivery_status"]
    )
    print(
        "Delay Days:",
        report["delivery_analysis"].get("delay_days")
    )

    print("\nREVIEW ANALYSIS")
    print("Review Score:", report["review_analysis"]["review_score"])
    print("Review:", report["review_analysis"]["review_comment"])

    print("\nAGENT FINDINGS")
    for finding in report["findings"]:
        print("-", finding)

    print("\nTOOLS USED")
    for tool in report["tools_used"]:
        print("-", tool)

    print("\n" + "=" * 55)

# =========================================================
# 7. RUN THE AGENT
# =========================================================

def main():

    print("=" * 55)
    print("       RECLAIM AI - CUSTOMER JOURNEY DETECTIVE")
    print("=" * 55)

    data = load_data()

    agent = CustomerJourneyDetective(data)

    order_id = input(
        "\nEnter an Olist Order ID (press Enter for a sample): "
    ).strip()

    if not order_id:
        delivered_orders = data["orders"][
            data["orders"]["order_status"] == "delivered"
        ]

        if delivered_orders.empty:
            print("No delivered orders found in the dataset.")
            return

        order_id = delivered_orders.iloc[0]["order_id"]
        print("\nUsing sample order:", order_id)

    report = agent.investigate(order_id)

    display_report(report)
    save_report(report)

if __name__ == "__main__":
    main()