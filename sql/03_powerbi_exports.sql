-- =====================================================================
-- 03_powerbi_exports.sql
-- Four result sets to export from MySQL Workbench as CSV for Power BI.
-- Run "USE" first, then run each query separately (select it, Ctrl+Enter),
-- then export the Result Grid to the file name written above the query.
-- Valid-sales filter used everywhere:
--   cancellations excluded, non-product lines excluded, quantity > 0, price > 0
-- =====================================================================

USE ecommerce_churn;

-- ---------------------------------------------------------------------
-- EXPORT 1  ->  monthly_revenue.csv
-- Columns: month, revenue, active_customers
-- ---------------------------------------------------------------------
SELECT DATE_FORMAT(o.invoice_date,'%Y-%m') AS month,
       ROUND(SUM(o.quantity*o.price),0)    AS revenue,
       COUNT(DISTINCT o.customer_id)       AS active_customers
FROM orders o JOIN products p ON o.stock_code = p.stock_code
WHERE o.is_cancellation = 0 AND p.is_non_product = 0
  AND o.quantity > 0 AND o.price > 0
GROUP BY month ORDER BY month;

-- ---------------------------------------------------------------------
-- EXPORT 2  ->  pareto.csv
-- Columns: quintile, customers, revenue, pct_of_revenue
-- ---------------------------------------------------------------------
WITH cust AS (
  SELECT o.customer_id, SUM(o.quantity*o.price) AS rev
  FROM orders o JOIN products p ON o.stock_code = p.stock_code
  WHERE o.is_cancellation = 0 AND p.is_non_product = 0
    AND o.quantity > 0 AND o.price > 0
  GROUP BY o.customer_id
),
ranked AS (
  SELECT rev, NTILE(5) OVER (ORDER BY rev DESC) AS quintile FROM cust
)
SELECT quintile,
       COUNT(*) AS customers,
       ROUND(SUM(rev),0) AS revenue,
       ROUND(100*SUM(rev)/SUM(SUM(rev)) OVER (),1) AS pct_of_revenue
FROM ranked GROUP BY quintile ORDER BY quintile;

-- ---------------------------------------------------------------------
-- EXPORT 3  ->  country_revenue.csv
-- Columns: country, customers, revenue
-- ---------------------------------------------------------------------
SELECT c.country,
       COUNT(DISTINCT o.customer_id)    AS customers,
       ROUND(SUM(o.quantity*o.price),0) AS revenue
FROM orders o
JOIN products  p ON o.stock_code  = p.stock_code
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.is_cancellation = 0 AND p.is_non_product = 0
  AND o.quantity > 0 AND o.price > 0
GROUP BY c.country ORDER BY revenue DESC LIMIT 10;

-- ---------------------------------------------------------------------
-- EXPORT 4  ->  kpi_summary.csv   (one row, feeds the 5 KPI cards)
-- Columns: total_revenue, customers, orders, avg_order_value, repeat_pct
-- Note: repeat_pct uses the repeat-rate definition from Q3
--       (all non-cancelled invoices), so it covers 5,881 customers.
-- ---------------------------------------------------------------------
SELECT k.total_revenue, k.customers, k.orders, k.avg_order_value, r.repeat_pct
FROM (
  SELECT ROUND(SUM(o.quantity*o.price),2)                           AS total_revenue,
         COUNT(DISTINCT o.customer_id)                              AS customers,
         COUNT(DISTINCT o.invoice)                                  AS orders,
         ROUND(SUM(o.quantity*o.price)/COUNT(DISTINCT o.invoice),2) AS avg_order_value
  FROM orders o JOIN products p ON o.stock_code = p.stock_code
  WHERE o.is_cancellation = 0 AND p.is_non_product = 0
    AND o.quantity > 0 AND o.price > 0
) k
CROSS JOIN (
  SELECT ROUND(100*SUM(n_orders > 1)/COUNT(*),1) AS repeat_pct
  FROM (
    SELECT customer_id, COUNT(DISTINCT invoice) AS n_orders
    FROM orders WHERE is_cancellation = 0
    GROUP BY customer_id
  ) c
) r;
