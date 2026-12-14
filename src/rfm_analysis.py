"""RFM customer segmentation (Recency, Frequency, Monetary value) on delivered Olist orders.

Run:  python src/rfm_analysis.py
Outputs: outputs/rfm_customers.csv, outputs/rfm_segment_summary.csv, outputs/rfm_segments.png
and a copy of rfm_customers.csv in outputs/powerbi/ for the dashboard.
"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

con = sqlite3.connect("data/olist.db")
orders = pd.read_sql_query("""
    SELECT c.customer_unique_id AS customer, o.order_id,
           date(o.order_purchase_timestamp) AS purchase_date,
           SUM(oi.price) AS revenue
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_id""", con, parse_dates=["purchase_date"])
con.close()

snapshot = orders["purchase_date"].max() + pd.Timedelta(days=1)
rfm = orders.groupby("customer").agg(
    recency_days=("purchase_date", lambda s: (snapshot - s.max()).days),
    frequency=("order_id", "nunique"),
    monetary=("revenue", "sum")).reset_index()


def quintile_score(series, ascending):
    """Score 1-5 using rank so ties never break the binning."""
    ranks = series.rank(method="first", ascending=ascending)
    return pd.qcut(ranks, 5, labels=[1, 2, 3, 4, 5]).astype(int)


rfm["R"] = quintile_score(rfm["recency_days"], ascending=False)  # recent buyers score higher
rfm["M"] = quintile_score(rfm["monetary"], ascending=True)
# Most Olist customers buy only once, so frequency is scored as a simple rule instead of quintiles
rfm["F"] = np.where(rfm["frequency"] >= 2, 2, 1)


def segment(r):
    if r.F == 2 and r.R >= 4: return "Champions"
    if r.F == 2:              return "Loyal (repeat buyers)"
    if r.R >= 4 and r.M >= 4: return "Recent high spenders"
    if r.R >= 4:              return "Recent customers"
    if r.R <= 2 and r.M >= 4: return "At-risk high spenders"
    if r.R <= 2:              return "Lapsed customers"
    return "Needs attention"


rfm["segment"] = rfm.apply(segment, axis=1)
Path("outputs/powerbi").mkdir(parents=True, exist_ok=True)
rfm.to_csv("outputs/rfm_customers.csv", index=False)
rfm.to_csv("outputs/powerbi/rfm_customers.csv", index=False)

summary = rfm.groupby("segment").agg(customers=("customer", "count"),
                                     revenue=("monetary", "sum"),
                                     avg_recency_days=("recency_days", "mean"),
                                     avg_order_value=("monetary", "mean")).round(1)
summary["pct_customers"] = (100 * summary["customers"] / summary["customers"].sum()).round(1)
summary["pct_revenue"] = (100 * summary["revenue"] / summary["revenue"].sum()).round(1)
summary = summary.sort_values("revenue", ascending=False)
summary.to_csv("outputs/rfm_segment_summary.csv")
print(summary.to_string())

ax = summary[["pct_customers", "pct_revenue"]].plot(kind="barh", figsize=(8, 4.5), color=["#9ecae1", "#08519c"])
ax.invert_yaxis(); ax.set_xlabel("% of total"); ax.set_title("Customer segments: share of customers vs share of revenue")
plt.tight_layout(); plt.savefig("outputs/rfm_segments.png", dpi=150)
print("\nSaved outputs/rfm_segment_summary.csv and outputs/rfm_segments.png")
