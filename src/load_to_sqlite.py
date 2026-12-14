"""Load the Olist CSV files into a local SQLite database (data/olist.db).

SQLite needs no installation. The SQL in ../sql is standard and works with
small changes in MySQL or PostgreSQL (date functions differ).

Run:  python src/load_to_sqlite.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

DATA = Path("data")
DB = DATA / "olist.db"
FILES = {  # table name -> csv file name (as downloaded from Kaggle)
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

missing = [f for f in FILES.values() if not (DATA / f).exists()]
if missing:
    raise SystemExit(f"Missing files in {DATA}/: {missing}\nSee data/README.md")

con = sqlite3.connect(DB)
for table, fname in FILES.items():
    df = pd.read_csv(DATA / fname)
    df.to_sql(table, con, if_exists="replace", index=False)
    print(f"{table:22s} {len(df):>8,} rows")
con.execute("CREATE INDEX IF NOT EXISTS ix_items_order ON order_items(order_id)")
con.execute("CREATE INDEX IF NOT EXISTS ix_orders_cust ON orders(customer_id)")
con.execute("CREATE INDEX IF NOT EXISTS ix_reviews_order ON order_reviews(order_id)")
con.commit(); con.close()
print(f"\nDatabase written to {DB}")
