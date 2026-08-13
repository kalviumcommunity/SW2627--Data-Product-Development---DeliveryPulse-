"""
Compare original vs optimized queries for three refactor tasks.

Usage:
  - Set DATABASE_URL env var to your DB connection string
  - Install requirements: pandas, sqlalchemy
  - Run: python scripts/validation/query_refactor_compare.py

This script measures wall time and DataFrame memory usage (approx) and compares column counts.
"""
import os
import time
import textwrap
import pandas as pd
from sqlalchemy import create_engine


DATABASE_URL = os.environ.get('DATABASE_URL')
if not DATABASE_URL:
    raise SystemExit('Set DATABASE_URL environment variable before running')

engine = create_engine(DATABASE_URL)


def time_and_mem(sql):
    start = time.perf_counter()
    df = pd.read_sql(sql, engine)
    elapsed = time.perf_counter() - start
    mem_bytes = df.memory_usage(deep=True).sum()
    return df, elapsed, mem_bytes


def fmt_bytes(b):
    for unit in ['B','KB','MB','GB']:
        if b < 1024.0:
            return f"{b:.1f}{unit}"
        b /= 1024.0
    return f"{b:.1f}TB"


def task1():
    original = textwrap.dedent("""
    SELECT *
    FROM transactions t
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE EXTRACT(YEAR FROM t.transaction_date) = 2024
    LIMIT 1000;
    """)

    optimized = textwrap.dedent("""
    SELECT
      t.transaction_id,
      t.transaction_date,
      t.amount,
      t.customer_id,
      c.customer_name,
      c.country,
      c.account_type
    FROM transactions t
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.transaction_date >= DATE '2024-01-01'
      AND t.transaction_date <  DATE '2025-01-01'
    LIMIT 1000;
    """)

    print('\n-- Task 1: SELECT * vs explicit columns --')
    df_o, t_o, m_o = time_and_mem(original)
    df_n, t_n, m_n = time_and_mem(optimized)

    print(f'Original: cols={df_o.shape[1]}, rows={df_o.shape[0]}, time={t_o:.3f}s, mem={fmt_bytes(m_o)}')
    print(f'Optimized: cols={df_n.shape[1]}, rows={df_n.shape[0]}, time={t_n:.3f}s, mem={fmt_bytes(m_n)}')
    print(f'Column reduction: {((df_o.shape[1]-df_n.shape[1])/df_o.shape[1]*100) if df_o.shape[1] else 0:.1f}%')


def task2():
    print('\n-- Task 2: filter before join --')
    transactions_count = pd.read_sql('SELECT COUNT(*) AS cnt FROM transactions', engine).iloc[0,0]
    print(f'Full transactions table rows: {transactions_count:,}')

    orig_sql = textwrap.dedent("""
    SELECT t.transaction_id, t.amount, c.customer_name, p.product_name
    FROM transactions t
    JOIN customers c ON t.customer_id = c.customer_id
    JOIN products p ON t.product_id = p.product_id
    WHERE t.transaction_date >= '2024-01-01'
      AND t.amount > 100
      AND c.country = 'USA'
    LIMIT 10;
    """)

    filtered_count_sql = textwrap.dedent("""
    SELECT COUNT(*) AS cnt FROM transactions
    WHERE transaction_date >= '2024-01-01' AND amount > 100
    """)
    filtered_count = pd.read_sql(filtered_count_sql, engine).iloc[0,0]
    print(f'Filtered transactions (before join): {filtered_count:,} ({filtered_count/transactions_count*100:.2f}%)')

    optimized_sql = textwrap.dedent("""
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
    LIMIT 10;
    """)

    # run a small sample to verify correctness
    df_orig, t_o, m_o = time_and_mem(orig_sql)
    df_opt, t_n, m_n = time_and_mem(optimized_sql)
    print(f'Original sample rows: {df_orig.shape[0]}, time={t_o:.3f}s')
    print(f'Optimized sample rows: {df_opt.shape[0]}, time={t_n:.3f}s')
    if df_orig.equals(df_opt):
        print('Result parity: identical')
    else:
        print('Result parity: differs (investigate)')

    print(f'Reduction factor: {transactions_count/filtered_count if filtered_count else float("inf"):.2f}x')


def task3():
    print('\n-- Task 3: CTEs vs nested subqueries --')
    orig = textwrap.dedent("""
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
    """)

    cte = textwrap.dedent("""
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
    """)

    df_o, t_o, m_o = time_and_mem(orig)
    df_n, t_n, m_n = time_and_mem(cte)
    print(f'Original: rows={df_o.shape[0]}, time={t_o:.3f}s')
    print(f'CTE: rows={df_n.shape[0]}, time={t_n:.3f}s')
    print('CTE is modular and each CTE can be queried independently for testing.')


def summary_table():
    comp = pd.DataFrame({
        'Metric': ['Columns Selected', 'Intermediate Rows', 'Filters Applied Before Join', 'Nesting Depth', 'Readability'],
        'Original': ['SELECT *', 'Large', 'No', 'Nested', 'Hard'],
        'Optimized': ['Explicit columns', 'Smaller', 'Yes (CTE)', 'Flat (CTE)', 'Clear']
    })
    print('\n-- Comparison Summary --')
    print(comp.to_string(index=False))


def main():
    task1()
    task2()
    task3()
    summary_table()


if __name__ == '__main__':
    main()
