-- KPI queries for the Olist e-commerce dataset (SQLite syntax).
-- Revenue = item price (excluding freight) of DELIVERED orders.
-- Each block starts with "-- name: <output_file_name>" and is executed by src/run_queries.py

-- name: kpi_summary
WITH order_rev AS (
    SELECT o.order_id, SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_id
)
SELECT COUNT(*)                         AS delivered_orders,
       ROUND(SUM(revenue), 2)           AS total_revenue,
       ROUND(AVG(revenue), 2)           AS avg_order_value
FROM order_rev;

-- name: monthly_revenue
SELECT strftime('%Y-%m', o.order_purchase_timestamp) AS month,
       COUNT(DISTINCT o.order_id)                    AS orders,
       ROUND(SUM(oi.price), 2)                       AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;

-- name: top_categories
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       COUNT(DISTINCT oi.order_id) AS orders,
       ROUND(SUM(oi.price), 2)     AS revenue
FROM order_items oi
JOIN orders o   ON o.order_id = oi.order_id AND o.order_status = 'delivered'
LEFT JOIN products p ON p.product_id = oi.product_id
LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name
GROUP BY category
ORDER BY revenue DESC
LIMIT 15;

-- name: repeat_purchase_rate
-- Customers are identified by customer_unique_id (customer_id changes with every order).
WITH cust_orders AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS n_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*)                                             AS customers,
       SUM(CASE WHEN n_orders > 1 THEN 1 ELSE 0 END)        AS repeat_customers,
       ROUND(100.0 * SUM(CASE WHEN n_orders > 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS repeat_purchase_rate_pct
FROM cust_orders;

-- name: delivery_performance_by_state
SELECT c.customer_state AS state,
       COUNT(*)         AS delivered_orders,
       ROUND(AVG(julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)), 1) AS avg_delivery_days,
       ROUND(100.0 * AVG(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1.0 ELSE 0 END), 2) AS late_delivery_pct
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
ORDER BY delivered_orders DESC;

-- name: review_score_late_vs_on_time
SELECT CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 'late' ELSE 'on_time' END AS delivery,
       COUNT(*)                         AS reviews,
       ROUND(AVG(r.review_score), 2)    AS avg_review_score
FROM orders o
JOIN order_reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery;

-- name: powerbi_orders
-- One row per delivered order, ready to import into Power BI.
SELECT o.order_id,
       c.customer_unique_id,
       c.customer_state,
       date(o.order_purchase_timestamp)                    AS purchase_date,
       ROUND(SUM(oi.price), 2)                             AS revenue,
       ROUND(SUM(oi.freight_value), 2)                     AS freight,
       ROUND(julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp), 1) AS delivery_days,
       CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END AS is_late,
       MAX(r.review_score)                                 AS review_score
FROM orders o
JOIN customers c   ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
LEFT JOIN order_reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
GROUP BY o.order_id;

-- name: powerbi_order_items
SELECT oi.order_id,
       COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       oi.price,
       oi.freight_value
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id AND o.order_status = 'delivered'
LEFT JOIN products p ON p.product_id = oi.product_id
LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name;
