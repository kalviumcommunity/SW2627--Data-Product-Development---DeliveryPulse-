"""
Join validation script
Run this from the repo root; requires SQLAlchemy and pandas.

Environment: set DATABASE_URL env var or edit `DATABASE_URL` below.

Usage:
    python scripts/validation/join_validation.py
"""
import os
import sys
import textwrap
import pandas as pd
from sqlalchemy import create_engine


DATABASE_URL = os.environ.get('DATABASE_URL')
if not DATABASE_URL:
    print('Please set DATABASE_URL environment variable (e.g. postgres://user:pass@host/db)')
    sys.exit(1)

engine = create_engine(DATABASE_URL)


def q(sql):
    return pd.read_sql(sql, engine)


def main():
    # Source counts
    customers_count = q('SELECT COUNT(*) AS cnt FROM customers').iloc[0]['cnt']
    orders_count = q('SELECT COUNT(*) AS cnt FROM orders').iloc[0]['cnt']
    order_items_count = q('SELECT COUNT(*) AS cnt FROM order_items').iloc[0]['cnt']

    print(f'Customers: {customers_count:,}')
    print(f'Orders: {orders_count:,}')
    print(f'Order items: {order_items_count:,}')
    print('\n-- LEFT JOIN (customers -> orders) rows --')

    left_join_rows = q('SELECT COUNT(*) AS cnt FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id').iloc[0]['cnt']
    inner_join_rows = q('SELECT COUNT(*) AS cnt FROM customers c INNER JOIN orders o ON c.customer_id = o.customer_id').iloc[0]['cnt']
    full_join_rows = None
    try:
        full_join_rows = q('SELECT COUNT(*) AS cnt FROM customers c FULL OUTER JOIN orders o ON c.customer_id = o.customer_id').iloc[0]['cnt']
    except Exception:
        # Some databases (e.g., MySQL) don't support FULL OUTER JOIN; ignore if fails
        pass

    print(f'LEFT JOIN rows: {left_join_rows:,} (>= customers: {customers_count:,})')
    print(f'INNER JOIN rows: {inner_join_rows:,} (matched pairs)')
    if full_join_rows is not None:
        print(f'FULL OUTER JOIN rows: {full_join_rows:,}')

    # Multiplication factor
    print('\n-- Multiplication / expansion analysis --')
    print(f'LEFT rows - customers = {left_join_rows - customers_count:,} extra rows')
    if customers_count > 0:
        factor = left_join_rows / customers_count
        print(f'Average rows per customer (LEFT join): {factor:.2f}')

    # Unmatched checks
    no_orders = q("""
        SELECT COUNT(*) AS cnt
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.order_id IS NULL
    """).iloc[0]['cnt']

    orphaned = q("""
        SELECT COUNT(*) AS cnt
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """).iloc[0]['cnt']

    print('\n-- Unmatched keys --')
    print(f'Customers with no orders: {no_orders:,} ({(no_orders/customers_count*100) if customers_count else 0:.1f}%)')
    print(f'Orphaned orders (no customer): {orphaned:,}')
    if orphaned > 0:
        print('⚠️ Orphaned orders found — investigate customer_id values and referential integrity')

    # Multi-table duplication check: aggregate order_items and compare
    print('\n-- Multi-table join duplication check --')
    order_items_total = q('SELECT SUM(quantity * unit_price) AS total FROM order_items').iloc[0]['total']
    aggregated = q('''
        SELECT SUM(oi.quantity * oi.unit_price) AS total
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        LEFT JOIN order_items oi ON o.order_id = oi.order_id
    ''').iloc[0]['total']

    print(f'order_items total (source): {order_items_total}')
    print(f'joined aggregated total: {aggregated}')
    if order_items_total and aggregated:
        if abs(order_items_total - aggregated) > 1e-6:
            print('⚠️ Totals differ — possible duplication or missing join matches')
        else:
            print('✓ Totals match — no unexpected duplication at current grain')

    # Print join documentation summary
    doc = textwrap.dedent('''
    JOIN DECISIONS

    - customers LEFT JOIN orders: keeps all customers, expands rows to orders (useful for per-customer order counts)
    - orders LEFT JOIN order_items: expands orders to items (useful for product revenue)
    - Aggregate at order-level before aggregating to customer-level to avoid double-counting when joining items
    ''')
    print('\n' + doc)


if __name__ == '__main__':
    main()
