# E-commerce Sales & Customer Analytics

End-to-end analytics on the public Olist Brazilian e-commerce dataset: SQL for business KPIs, Python for RFM customer
segmentation, and a Power BI dashboard for sales, customer and delivery performance.

## What this project does
- **SQL:** loads 7 related tables into a SQLite database and calculates KPIs: revenue, average order value,
  monthly trend, top categories, repeat-purchase rate, delivery time and late-delivery rate, and review score vs delivery
- **Python:** RFM analysis (recency, frequency, monetary value) to segment customers and compare each segment's share
  of customers with its share of revenue
- **Power BI:** a 3-page interactive dashboard built from the exported CSVs (see `powerbi/DASHBOARD_GUIDE.md`)

## Tech stack
SQL (SQLite; portable to MySQL/PostgreSQL), Python, pandas, Matplotlib, Power BI (DAX)

## Project structure
```
data/        Olist CSVs (not committed) and the generated olist.db
sql/         kpi_queries.sql
src/         load_to_sqlite.py, run_queries.py, rfm_analysis.py
outputs/     query results, RFM tables and charts
powerbi/     dashboard guide, .pbix file and screenshots
```

## How to run
```bash
pip install -r requirements.txt
# download the dataset into data/ (see data/README.md)
python src/load_to_sqlite.py
python src/run_queries.py
python src/rfm_analysis.py
```

## Results
_Run the scripts, then add your real numbers here (KPI table from `outputs/kpi_summary.csv`, the RFM chart, and
dashboard screenshots)._

## Key insights
_Write 3-4 bullets in your own words, for example about repeat-purchase rate, which segments drive revenue,
and how late deliveries relate to review scores._

## Notes
Revenue is item price excluding freight, for delivered orders only. Customers are identified by `customer_unique_id`.
