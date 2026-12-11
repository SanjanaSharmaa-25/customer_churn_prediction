import pandas as pd
from load_to_db import get_engine

CHURN_WINDOW_DAYS = 90

engine = get_engine()
orders = pd.read_sql(
    """
    SELECT o.customer_id, o.invoice, o.invoice_date, o.quantity, o.price,
           o.is_cancellation, p.is_non_product
    FROM orders o
    JOIN products p ON o.stock_code = p.stock_code
    """,
    engine,
    parse_dates=["invoice_date"],
)

# --- Snapshot date ---
max_date = orders["invoice_date"].max()
snapshot = max_date - pd.Timedelta(days=CHURN_WINDOW_DAYS)
print("Max date:", max_date, "| Snapshot:", snapshot)

# --- Valid sales (same filter as our SQL queries) ---
valid = (
    (orders["is_cancellation"] == 0)
    & (orders["is_non_product"] == 0)
    & (orders["quantity"] > 0)
    & (orders["price"] > 0)
)
sales = orders[valid].copy()
sales["revenue"] = sales["quantity"] * sales["price"]

history_sales = sales[sales["invoice_date"] < snapshot]
future_sales = sales[sales["invoice_date"] >= snapshot]
history_all = orders[orders["invoice_date"] < snapshot]

# --- Features (only from BEFORE snapshot) ---
feat = history_sales.groupby("customer_id").agg(
    last_purchase=("invoice_date", "max"),
    first_purchase=("invoice_date", "min"),
    frequency=("invoice", "nunique"),
    monetary=("revenue", "sum"),
).reset_index()

feat["recency_days"] = (snapshot - feat["last_purchase"]).dt.days
feat["tenure_days"] = (snapshot - feat["first_purchase"]).dt.days
feat["avg_order_value"] = feat["monetary"] / feat["frequency"]

cancel = history_all.groupby("customer_id").agg(
    cancel_lines=("is_cancellation", "sum"),
    total_lines=("invoice", "size"),
).reset_index()
cancel["cancel_rate"] = cancel["cancel_lines"] / cancel["total_lines"]
feat = feat.merge(cancel[["customer_id", "cancel_rate"]], on="customer_id", how="left")

# --- Label: churn = no valid purchase in the next 90 days ---
active_after = set(future_sales["customer_id"].unique())
feat["churn"] = (~feat["customer_id"].isin(active_after)).astype(int)

feat = feat.drop(columns=["last_purchase", "first_purchase"])

print("Customers in dataset:", len(feat))
print("Churn rate:", round(feat["churn"].mean() * 100, 1), "%")
print(feat.head())

feat.to_csv("data/processed/churn_features.csv", index=False)
print("Saved data/processed/churn_features.csv")