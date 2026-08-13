-- Join validation queries (customers / orders / order_items / products)

-- Task 1: LEFT JOIN aggregated
SELECT 
    c.customer_id,
    c.customer_type,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(o.order_amount) AS total_spent
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.customer_type
ORDER BY total_spent DESC NULLS LAST;

-- Task 2a: customers with NO orders
SELECT c.customer_id, c.customer_type, c.signup_date
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
ORDER BY c.signup_date;

-- Task 2b: orders with NO matching customer (orphaned orders)
SELECT o.order_id, o.customer_id, o.order_date
FROM orders o
LEFT JOIN customers c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL
ORDER BY o.order_date;

-- Task 3: compare join types (counts only)
-- INNER JOIN: only matched
SELECT COUNT(*) AS inner_rows
FROM customers c
INNER JOIN orders o ON c.customer_id = o.customer_id;

-- LEFT JOIN: all customers
SELECT COUNT(*) AS left_rows
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id;

-- FULL OUTER JOIN: all records
SELECT COUNT(*) AS full_rows
FROM customers c
FULL OUTER JOIN orders o ON c.customer_id = o.customer_id;

-- Task 4: multi-table join (detailed line items)
SELECT 
    c.customer_id,
    c.customer_type,
    o.order_id,
    o.order_date,
    oi.product_id,
    p.product_name,
    oi.quantity,
    oi.unit_price,
    (oi.quantity * oi.unit_price) AS line_total
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
LEFT JOIN order_items oi ON o.order_id = oi.order_id
LEFT JOIN products p ON oi.product_id = p.product_id
WHERE c.customer_type = 'Enterprise'
ORDER BY o.order_date DESC
LIMIT 1000;

-- Task 4b: aggregate order_items to order level to avoid duplication when summarizing customers
SELECT oi.order_id, SUM(oi.quantity * oi.unit_price) AS order_total
FROM order_items oi
GROUP BY oi.order_id;
