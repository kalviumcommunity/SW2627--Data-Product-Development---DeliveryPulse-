-- Refactor Queries: originals and optimized versions

-- Task 1: SELECT * -> explicit columns
-- Original (inefficient)
SELECT *
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
WHERE EXTRACT(YEAR FROM t.transaction_date) = 2024
LIMIT 1000;

-- Optimized: explicit columns and date range (reduces function use and allows index usage)
SELECT
  t.transaction_id,    -- reporting key
  t.transaction_date,  -- for time-series analysis
  t.amount,            -- revenue per transaction
  t.customer_id,       -- FK
  c.customer_name,     -- display name
  c.country,           -- segmentation
  c.account_type       -- tiering
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
WHERE t.transaction_date >= DATE '2024-01-01'
  AND t.transaction_date <  DATE '2025-01-01'
LIMIT 1000;

-- Task 2: Filter before joins (use CTE)
-- Original: join first then filter (less efficient when transactions is big)
SELECT t.transaction_id, t.amount, c.customer_name, p.product_name
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
JOIN products p ON t.product_id = p.product_id
WHERE t.transaction_date >= '2024-01-01'
  AND t.amount > 100
  AND c.country = 'USA'
LIMIT 5000;

-- Optimized: filter transactions first
WITH filtered_trans AS (
  SELECT transaction_id, transaction_date, amount, customer_id, product_id
  FROM transactions
  WHERE transaction_date >= '2024-01-01'
    AND amount > 100
)
SELECT ft.transaction_id, ft.amount, c.customer_name, p.product_name
FROM filtered_trans ft
JOIN customers c ON ft.customer_id = c.customer_id
JOIN products p ON ft.product_id = p.product_id
WHERE c.country = 'USA'
LIMIT 5000;

-- Task 3: Nested subqueries -> CTEs for readability and testability
-- Original (nested subqueries)
SELECT customer_segment, AVG(revenue_per_transaction) as avg_transaction_value
FROM (
  SELECT 
    c.customer_segment,
    AVG(t.amount) as revenue_per_transaction,
    COUNT(DISTINCT t.transaction_id) as transaction_count
  FROM (
    SELECT t.transaction_id, t.amount, t.customer_id
    FROM transactions t
    WHERE t.transaction_date >= '2024-01-01'
  ) t
  JOIN customers c ON t.customer_id = c.customer_id
  GROUP BY c.customer_segment
) grouped
ORDER BY avg_transaction_value DESC;

-- Optimized: CTEs
WITH recent_transactions AS (
  SELECT transaction_id, amount, customer_id
  FROM transactions
  WHERE transaction_date >= '2024-01-01'
),
customer_with_segment AS (
  SELECT rt.transaction_id, rt.amount, c.customer_segment
  FROM recent_transactions rt
  JOIN customers c ON rt.customer_id = c.customer_id
),
segment_metrics AS (
  SELECT customer_segment,
         COUNT(DISTINCT transaction_id) AS transaction_count,
         AVG(amount) AS avg_transaction_value,
         SUM(amount) AS total_revenue
  FROM customer_with_segment
  GROUP BY customer_segment
)
SELECT customer_segment, avg_transaction_value, transaction_count, total_revenue
FROM segment_metrics
ORDER BY avg_transaction_value DESC;
