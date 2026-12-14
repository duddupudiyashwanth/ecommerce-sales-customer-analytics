# Building the Power BI dashboard

Power BI files cannot be generated from code, so build the dashboard yourself in Power BI Desktop (free, Windows).
This guide lists the data, the measures and a suggested layout. Save the finished file as `powerbi/ecommerce_dashboard.pbix`
and add screenshots to `powerbi/screenshots/`.

## 1. Import data
After running the Python scripts, import these CSVs from `outputs/powerbi/`:
- `powerbi_orders.csv` (one row per delivered order)
- `powerbi_order_items.csv` (items with category)
- `rfm_customers.csv` (customer segments)

In Power Query, set `purchase_date` to **Date** and `revenue`, `freight`, `delivery_days` to **Decimal Number**.
Create a Date table: `Date = CALENDARAUTO()` and relate `Date[Date]` to `powerbi_orders[purchase_date]`.
Relate `powerbi_orders[order_id]` to `powerbi_order_items[order_id]` (one to many).
Relate `rfm_customers[customer]` to `powerbi_orders[customer_unique_id]` (one to many).

## 2. DAX measures
```DAX
Total Revenue = SUM(powerbi_orders[revenue])
Orders = DISTINCTCOUNT(powerbi_orders[order_id])
Avg Order Value = DIVIDE([Total Revenue], [Orders])
Late Delivery % = AVERAGE(powerbi_orders[is_late])
Avg Delivery Days = AVERAGE(powerbi_orders[delivery_days])
Avg Review Score = AVERAGE(powerbi_orders[review_score])
Customers = DISTINCTCOUNT(powerbi_orders[customer_unique_id])
Repeat Customers =
    COUNTROWS(FILTER(VALUES(powerbi_orders[customer_unique_id]),
              CALCULATE(DISTINCTCOUNT(powerbi_orders[order_id])) > 1))
Repeat Purchase Rate = DIVIDE([Repeat Customers], [Customers])
Revenue MoM % =
    VAR prev = CALCULATE([Total Revenue], DATEADD('Date'[Date], -1, MONTH))
    RETURN DIVIDE([Total Revenue] - prev, prev)
```

## 3. Suggested pages
1. **Sales overview:** KPI cards (Total Revenue, Orders, Avg Order Value), monthly revenue line chart, top 10 categories bar chart, slicers for year and state.
2. **Customers:** segment share of customers vs revenue (from `rfm_customers`), repeat purchase rate card, table of segments.
3. **Delivery performance:** map or bar chart of Late Delivery % by state, Avg Delivery Days, Avg Review Score for late vs on-time orders.

Add a title, consistent colours and a short text box with 2-3 insights you actually found.
