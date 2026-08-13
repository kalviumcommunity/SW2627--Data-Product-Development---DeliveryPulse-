Query Refactors: SELECT *, filter-before-join, and CTE restructuring
====================================================================

Purpose
-------
Refactor the slow dashboard SQL using three patterns: remove `SELECT *`, filter before joins, and restructure nested logic with CTEs. Provide side-by-side comparisons, a Python script to execute and measure, and PR instructions.

Files added
-----------
- `scripts/sql/refactor_queries.sql` — original and refactored SQL for Tasks 1–3.
- `scripts/validation/query_refactor_compare.py` — runs original and refactored queries, measures time and memory, and produces comparison tables.

Task 1 — SELECT * to explicit columns
-------------------------------------
Original (inefficient):
```sql
SELECT *
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
WHERE EXTRACT(YEAR FROM t.transaction_date) = 2024
LIMIT 1000;
```

Refactored (explicit columns):
```sql
SELECT
  t.transaction_id,           -- identifies the transaction (reporting key)
  t.transaction_date,         -- used for time-series and filtering
  t.amount,                   -- business metric: revenue per transaction
  t.customer_id,              -- FK to join back if needed
  c.customer_name,            -- human-readable customer identifier
  c.country,                  -- segmentation / geo analysis
  c.account_type               -- customer tier for segmenting analyses
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
WHERE t.transaction_date >= DATE '2024-01-01'
  AND t.transaction_date <  DATE '2025-01-01'
LIMIT 1000;
```

Why: selecting only needed columns reduces I/O, network transfer, and memory footprint. Each listed column is chosen to answer concrete questions noted above.

Task 2 — Filter BEFORE joining
--------------------------------
Original (filters applied after join):
```sql
SELECT t.transaction_id, t.amount, c.customer_name, p.product_name
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
JOIN products p ON t.product_id = p.product_id
WHERE t.transaction_date >= '2024-01-01'
  AND t.amount > 100
  AND c.country = 'USA'
LIMIT 5000;
```

Refactored (filter first using CTE):
```sql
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
```

Why: reducing the `transactions` set before joining lowers intermediate join work and memory usage.

Task 3 — Replace nested subqueries with CTEs
-------------------------------------------
Original (nested):
```sql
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
```

Refactored (CTEs):
```sql
WITH recent_transactions AS (
  -- Step 1: Filter to recent data
  SELECT transaction_id, amount, customer_id
  FROM transactions
  WHERE transaction_date >= '2024-01-01'
),
customer_with_segment AS (
  -- Step 2: Attach customer segment
  SELECT rt.transaction_id, rt.amount, c.customer_segment
  FROM recent_transactions rt
  JOIN customers c ON rt.customer_id = c.customer_id
),
segment_metrics AS (
  -- Step 3: Compute segment-level stats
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
```

Why: CTEs make each step testable and readable; they also allow the planner to better optimize intermediate work in many DB engines.

How to run the comparison (script)
----------------------------------
Use `python scripts/validation/query_refactor_compare.py` (requires `pandas`, `sqlalchemy`). Set `DATABASE_URL` env var first.

PR instructions
---------------
Create branch, add files, commit, push, and open PR. Example:
```bash
git checkout -b refactor/sql-query-optimizations
git add docs/query_refactors.md scripts/sql/refactor_queries.sql scripts/validation/query_refactor_compare.py
git commit -m "refactor: SQL query optimizations (SELECT*, filter-before-join, CTEs)"
git push --set-upstream origin refactor/sql-query-optimizations
# gh pr create --fill --base main --title "refactor: SQL query optimizations" --body "Adds refactors, comparison script, and docs"
```
