"""Run every query in sql/kpi_queries.sql and save the results as CSV files in outputs/.

Run:  python src/run_queries.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

con = sqlite3.connect("data/olist.db")
sql = Path("sql/kpi_queries.sql").read_text()
blocks = re.split(r"^-- name:\s*(\w+)\s*$", sql, flags=re.M)[1:]  # [name, body, name, body, ...]
Path("outputs").mkdir(exist_ok=True)
Path("outputs/powerbi").mkdir(exist_ok=True)

for name, body in zip(blocks[::2], blocks[1::2]):
    df = pd.read_sql_query(body, con)
    folder = "outputs/powerbi" if name.startswith("powerbi_") else "outputs"
    df.to_csv(f"{folder}/{name}.csv", index=False)
    print(f"--- {name} ({len(df):,} rows)")
    if len(df) <= 15:
        print(df.to_string(index=False))
con.close()
