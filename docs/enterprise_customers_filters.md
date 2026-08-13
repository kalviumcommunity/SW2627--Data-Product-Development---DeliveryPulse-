Enterprise Customers: WHERE vs HAVING — Patterns and Examples
=============================================================

Purpose
-------
Show how to correctly filter customers with > $10,000 annual spending, and document WHEN to use `WHERE` vs `HAVING`. Include 5 example queries that the team can reuse.

Key pattern
-----------
- Use `WHERE` to filter individual rows before aggregation (data quality, date ranges, remove refunds, valid status).
- Use `HAVING` to filter groups after aggregation (e.g., customers whose sum(amount) > X).
- Typical flow: apply `WHERE` for cleanliness and correctness, then `GROUP BY` and aggregates, then `HAVING` for business thresholds.

Quick checklist
---------------
- Data-quality filters -> `WHERE` (remove NULLs, test flags, bad timestamps)
- Business thresholds on aggregates -> `HAVING`
- Use both when you need to enforce row-level quality and group-level thresholds

Examples
--------

Task 1 — WHERE Filtering (filter rows before grouping)
------------------------------------------------------
-- Use `WHERE` for data-quality checks and row-level validity. These reduce the input set and avoid aggregating bad rows.
SELECT
    customer_id,
    SUM(amount) AS annual_revenue,
    COUNT(*) AS transaction_count
FROM transactions
WHERE transaction_date >= DATE '2024-01-01'  -- keep target year onward
  AND amount > 0                              -- remove refunds/negative rows
  AND transaction_status = 'completed'        -- only count completed transactions
GROUP BY customer_id
ORDER BY annual_revenue DESC;

Why these WHERE conditions?
- `transaction_date` limits the period of analysis.
- `amount > 0` avoids counting refunds or corrections toward revenue.
- `transaction_status = 'completed'` excludes pending/failed transactions.

Task 2 — GROUP BY and Aggregation (2+ dimensions, multiple aggregates)
---------------------------------------------------------------------
-- Show grouping on multiple dimensions and 3+ aggregate functions.
SELECT
    c.customer_type,
    DATE_TRUNC('month', t.transaction_date)::DATE AS month,
    COUNT(DISTINCT t.customer_id) AS unique_customers,
    COUNT(*) AS transaction_count,
    SUM(t.amount) AS monthly_revenue,
    AVG(t.amount) AS avg_transaction
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
WHERE t.transaction_date >= DATE '2024-01-01'  -- row-level filter before grouping
GROUP BY c.customer_type, DATE_TRUNC('month', t.transaction_date)
ORDER BY month DESC;

Why this pattern?
- `WHERE` reduces rows and keeps grouping faster and accurate.
- Multiple aggregates show counts, sums and averages for the team to validate segment health.

Task 3 — HAVING Filtering (filter groups after aggregation)
---------------------------------------------------------
-- Use `HAVING` to filter aggregated groups (e.g., customers with > $10k annual spend).
SELECT
    customer_id,
    COUNT(*) AS transaction_count,
    SUM(amount) AS annual_revenue
FROM transactions
WHERE transaction_date >= DATE '2024-01-01'   -- row-level prefilter
GROUP BY customer_id
HAVING SUM(amount) > 10000                    -- filter groups by aggregated revenue
  AND COUNT(*) >= 5                            -- ensure reasonable activity
ORDER BY annual_revenue DESC;

When to use HAVING vs WHERE?
- `WHERE` filters raw rows (fast, reduces work).
- `HAVING` filters groups after aggregates are computed (useful for business thresholds).

Task 4 — WHERE + HAVING Combined (real-world example)
----------------------------------------------------
-- Use `WHERE` for data-quality and `HAVING` for business thresholds on groups.
SELECT
    c.customer_type,
    COUNT(DISTINCT t.customer_id) AS segment_customers,
    SUM(t.amount) AS segment_revenue,
    ROUND(AVG(t.amount), 2) AS avg_order_value
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
WHERE t.transaction_date >= DATE '2024-01-01'      -- WHERE: limit period
  AND t.transaction_status = 'completed'           -- WHERE: quality
  AND t.amount > 0                                 -- WHERE: logical validity
GROUP BY c.customer_type
HAVING COUNT(DISTINCT t.customer_id) >= 100       -- HAVING: require segment size
  AND SUM(t.amount) > 100000                       -- HAVING: business-level threshold
ORDER BY segment_revenue DESC;

Task 5 — ORDER BY and Ranking (top N segments)
-----------------------------------------------
-- Use window functions and ORDER BY to rank and limit results.
SELECT
    c.customer_type,
    c.industry,
    COUNT(DISTINCT t.customer_id) AS customers,
    SUM(t.amount) AS total_revenue,
    ROUND(AVG(t.amount), 2) AS avg_order,
    RANK() OVER (ORDER BY SUM(t.amount) DESC) AS revenue_rank
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
WHERE t.transaction_date >= DATE '2024-01-01'
GROUP BY c.customer_type, c.industry
HAVING COUNT(DISTINCT t.customer_id) >= 10
ORDER BY total_revenue DESC
LIMIT 20;  -- top 20 segments

Pattern Summary for the team
----------------------------
- Always apply row-level filters in `WHERE` to exclude invalid rows and narrow the dataset.
- Compute aggregations with `GROUP BY`.
- Apply business thresholds (e.g., > $10k) with `HAVING` after aggregation.
- Use `ORDER BY` / window functions to rank and limit results.

How to create a PR with these changes
-------------------------------------
Run (locally) from your repo root:

```bash
git checkout -b docs/enterprise-filters-queries
git add docs/enterprise_customers_filters.md scripts/sql/enterprise_customers_queries.sql
git commit -m "docs: add WHERE/HAVING patterns and example queries for enterprise customers"
git push --set-upstream origin docs/enterprise-filters-queries
# Create PR via GitHub web UI or the CLI:
# gh pr create --fill --base main --title "docs: WHERE/HAVING patterns + queries" --body "Adds examples and guidance for filtering before/after aggregation"
```

Replace `origin` and `main` with your remote and default branch if different. After `gh pr create` the CLI prints a PR URL — paste that back here to share.
