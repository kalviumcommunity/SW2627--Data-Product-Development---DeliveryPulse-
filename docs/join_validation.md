Join Validation: customers ↔ orders — checks and documentation
=============================================================

Purpose
-------
Validate joins between `customers` and `orders` (and related tables). Provide SQL and Python checks to detect duplicates, unmatched keys, and explain row-count changes so analysts can trust joins.

Summary of dataset (example counts)
- `customers`: 1000 rows (PK: `customer_id`)
- `orders`: 5000 rows (FK: `customer_id`)
- Expected joined rows (LEFT JOIN customers->orders): 5000 rows (one row per order, customers with no orders still appear once)

Checklist to validate a join
---------------------------
1. Count rows pre-join (each source table).
2. Run join and compare row counts before/after.
3. Detect unmatched keys using `LEFT JOIN ... WHERE ... IS NULL`.
4. Compare `INNER`, `LEFT`, and `FULL OUTER` joins and document differences.
5. For multi-table joins, validate aggregation levels and avoid double-counting by aggregating at the correct grain.

SQL examples (see scripts/sql/join_validation_queries.sql for runnable queries)
--------------------------------------------------------------------------------

Task 1: LEFT JOIN with row count validation

-- All customers with their orders (customers repeated when multiple orders exist)
SELECT 
    c.customer_id,
    c.customer_type,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(o.order_amount) AS total_spent
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.customer_type
ORDER BY total_spent DESC NULLS LAST;

Why rows increase
- LEFT JOIN keeps all customers; customers with multiple orders will appear with aggregated counts — the JOIN itself doesn't multiply rows in the aggregated result, but a non-aggregated joined result will have one row per (customer,order) pair, increasing rows from 1000→5000.

Task 2: Detect unmatched keys

-- Customers with NO orders
SELECT c.customer_id, c.customer_type, c.signup_date
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
ORDER BY c.signup_date;

-- Orders with NO matching customer (orphaned orders)
SELECT o.order_id, o.customer_id, o.order_date
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL
ORDER BY o.order_date;

Task 3: Compare join types (INNER | LEFT | FULL)

-- INNER JOIN: only matched pairs
SELECT c.customer_id, o.order_id
FROM customers c
INNER JOIN orders o ON c.customer_id = o.customer_id;

-- LEFT JOIN: all customers and matched orders
SELECT c.customer_id, o.order_id
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id;

-- FULL OUTER JOIN: all records from both tables
SELECT c.customer_id, o.order_id
FROM customers c
FULL OUTER JOIN orders o ON c.customer_id = o.customer_id;

Task 4: Multi-table join considerations

When joining `customers -> orders -> order_items -> products` the base row-count will typically expand from orders → order_items (one order can have many items).

Guideline: Aggregate at the correct grain. If you want order-level totals, aggregate `order_items` into order totals first, then join to `orders` and `customers`.

Task 5: Document join decisions (example)

JOIN STRATEGY DOCUMENTATION

Table: customers (1000 rows, PK: customer_id)
Table: orders (5000 rows, FK: customer_id)
Table: order_items (8000 rows, FK: order_id)
Table: products (500 rows, PK: product_id)

Decision 1: customers LEFT JOIN orders
- Purpose: Include customers with no orders for retention and churn analysis
- Row count change: 1000 → 5000 (non-aggregated join expands rows; aggregated results group by customer)
- Unmatched: customers with no orders are retained (useful for churn)
- Business use: Customer lifetime value, segment conversion

Decision 2: orders LEFT JOIN order_items
- Purpose: Expand orders to line-items for product-level revenue
- Row count change: 5000 → 8000 (orders with multiple items)
- Unmatched: investigate orders with no items (should be rare)

Decision 3: Full 3-table join
- Purpose: Detailed analytical view
- Risk: double-counting revenue if aggregating at the item-level but reporting at the customer-level without proper grouping
- Solution: Aggregate `line_total` per order before computing customer totals

How to run the Python validator
------------------------------
Save DB connection details as `DATABASE_URL` env var or modify the script to supply a connection string.

Run:
```bash
python scripts/validation/join_validation.py
```

If you want this committed and opened as a PR, run (from repo root):
```bash
git checkout -b docs/join-validation
git add docs/join_validation.md scripts/sql/join_validation_queries.sql scripts/validation/join_validation.py
git commit -m "docs: add join validation checks and scripts"
git push --set-upstream origin docs/join-validation
# gh pr create --fill --base main --title "docs: join validation checks" --body "Adds join validation SQL and Python script"
```
