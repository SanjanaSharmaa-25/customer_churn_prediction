USE ecommerce_churn;

SELECT COUNT(*)                    AS order_lines,
       COUNT(DISTINCT customer_id) AS customers,
       MIN(invoice_date)           AS first_date,
       MAX(invoice_date)           AS last_date,
       SUM(is_cancellation)        AS cancel_lines
FROM orders;
#Create the index for fast working
CREATE INDEX idx_orders_date    ON orders(invoice_date);
CREATE INDEX idx_orders_invoice ON orders(invoice);
CREATE INDEX idx_orders_cust    ON orders(customer_id);

#Business KPIs
SELECT ROUND(SUM(o.quantity*o.price),2)                          AS total_revenue,
       COUNT(DISTINCT o.customer_id)                             AS customers,
       COUNT(DISTINCT o.invoice)                                 AS orders,
       ROUND(SUM(o.quantity*o.price)/COUNT(DISTINCT o.invoice),2) AS avg_order_value
FROM orders o JOIN products p ON o.stock_code = p.stock_code
WHERE o.is_cancellation = 0 AND p.is_non_product = 0
  AND o.quantity > 0 AND o.price > 0;
  
  #Monthly revenue trend
  SELECT DATE_FORMAT(o.invoice_date,'%Y-%m') AS month,
       ROUND(SUM(o.quantity*o.price),0)    AS revenue,
       COUNT(DISTINCT o.customer_id)       AS active_customers
FROM orders o JOIN products p ON o.stock_code = p.stock_code
WHERE o.is_cancellation = 0 AND p.is_non_product = 0
  AND o.quantity > 0 AND o.price > 0
GROUP BY month ORDER BY month;

#Repeat-customer rate
WITH c AS (
  SELECT customer_id, COUNT(DISTINCT invoice) AS n_orders
  FROM orders WHERE is_cancellation = 0
  GROUP BY customer_id
)
SELECT COUNT(*) AS customers,
       SUM(n_orders > 1) AS repeat_customers,
       ROUND(100*SUM(n_orders > 1)/COUNT(*),1) AS repeat_pct
FROM c;

# Pareto: top customers  revenue share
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

#Country-wise revenue (top 10)

SELECT c.country,
       COUNT(DISTINCT o.customer_id)    AS customers,
       ROUND(SUM(o.quantity*o.price),0) AS revenue
FROM orders o
JOIN products  p ON o.stock_code  = p.stock_code
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.is_cancellation = 0 AND p.is_non_product = 0
  AND o.quantity > 0 AND o.price > 0
GROUP BY c.country ORDER BY revenue DESC LIMIT 10;

#RFM-lite (top 20 customers)
SELECT o.customer_id,
       DATEDIFF((SELECT MAX(invoice_date) FROM orders), MAX(o.invoice_date)) AS recency_days,
       COUNT(DISTINCT o.invoice)        AS frequency,
       ROUND(SUM(o.quantity*o.price),2) AS monetary
FROM orders o JOIN products p ON o.stock_code = p.stock_code
WHERE o.is_cancellation = 0 AND p.is_non_product = 0
  AND o.quantity > 0 AND o.price > 0
GROUP BY o.customer_id
ORDER BY monetary DESC LIMIT 20;
  
  
