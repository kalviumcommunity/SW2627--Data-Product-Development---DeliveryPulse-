import os
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta

DB_PATH = 'data/validation.db'
TOLERANCE_PCT = 0.1

def sqlite_month(d):
    """Custom SQLite function to return the month integer from a date string."""
    if not d:
        return None
    try:
        # Handle keyword simulation or direct dates
        if d == 'now' or d == 'CURRENT_DATE':
            return datetime.now().month
        return datetime.strptime(d.split()[0], "%Y-%m-%d").month
    except Exception:
        return 8

def setup_validation_db():
    """Initializes the SQLite validation database with logins and orders tables."""
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS logins;")
    cursor.execute("DROP TABLE IF EXISTS orders;")
    
    cursor.execute("""
    CREATE TABLE logins (
        login_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        login_date TEXT NOT NULL
    );
    """)
    
    cursor.execute("""
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        order_amount REAL NOT NULL,
        order_date TEXT NOT NULL
    );
    """)
    
    # 1. Populate Logins (simulation date is 2026-01-15)
    # Generate 150 logins between 2025-12-10 and 2026-01-15
    np.random.seed(42)
    start_login_date = datetime(2025, 12, 10)
    logins = []
    for _ in range(150):
        user_id = int(np.random.randint(1001, 1050))
        days_offset = int(np.random.randint(0, 36))
        log_date = (start_login_date + timedelta(days=days_offset)).strftime("%Y-%m-%d")
        logins.append((user_id, log_date))
    cursor.executemany("INSERT INTO logins (user_id, login_date) VALUES (?, ?);", logins)
    
    # 2. Populate Orders spanning December 2025 and January 2026 (to test year boundary)
    # Generate customers spending in Dec 2025 and Jan 2026
    orders = []
    
    # Dec 2025 (Month 12) orders: 20 active customers
    dec_customers = list(range(1, 21))
    for cust in dec_customers:
        # Spending > 0
        orders.append((cust, round(float(np.random.exponential(100) + 15), 2), "2025-12-15"))
        
    # Jan 2026 (Month 1) orders: 12 of the previous customers make another order
    # (Leaving 8 customers churned!)
    jan_retained_customers = dec_customers[:12]
    for cust in jan_retained_customers:
        orders.append((cust, round(float(np.random.exponential(100) + 15), 2), "2026-01-10"))
        
    # Add 5 brand-new customers in Jan 2026 to ensure database has orders
    for cust in range(30, 35):
        orders.append((cust, round(float(np.random.exponential(100) + 15), 2), "2026-01-12"))
        
    cursor.executemany("INSERT INTO orders (customer_id, order_amount, order_date) VALUES (?, ?, ?);", orders)
    
    conn.commit()
    conn.close()
    print("Validation database initialized with logins and order records.")

def run_validation(conn, churn_sql_query):
    """Computes all three metrics in both SQL and Python, and returns the comparison report."""
    
    # 1. Fetch tables as DataFrames for Python calculations
    logins_df = pd.read_sql("SELECT * FROM logins", conn)
    orders_df = pd.read_sql("SELECT * FROM orders", conn)
    
    # Metric 1: Active Users (30-day trailing from simulated date 2026-01-15)
    # SQL
    sql_metric1 = pd.read_sql("""
        SELECT COUNT(DISTINCT user_id) as active_users
        FROM logins
        WHERE login_date >= date('2026-01-15', '-30 days');
    """, conn).iloc[0, 0]
    
    # Python
    sim_date = date(2026, 1, 15)
    cutoff_date = str(sim_date - timedelta(days=30))
    py_metric1 = logins_df[logins_df['login_date'] >= cutoff_date]['user_id'].nunique()
    
    # Metric 2: Average Order Value (AOV)
    # SQL
    sql_metric2 = pd.read_sql("SELECT AVG(order_amount) as aov FROM orders;", conn).iloc[0, 0]
    sql_metric2 = round(float(sql_metric2), 2)
    # Python
    py_metric2 = round(float(orders_df['order_amount'].mean()), 2)
    
    # Metric 3: Churn
    # SQL
    sql_metric3 = pd.read_sql(churn_sql_query, conn).iloc[0, 0]
    
    # Python (Year-aware monthly filter)
    orders_df['order_date_dt'] = pd.to_datetime(orders_df['order_date'])
    
    # Customers active in Dec 2025 (Month 12) with spending > 0
    c1 = set(orders_df[
        (orders_df['order_date_dt'].dt.month == 12) & 
        (orders_df['order_date_dt'].dt.year == 2025) & 
        (orders_df['order_amount'] > 0)
    ]['customer_id'].unique())
    
    # Customers active in Jan 2026 (Month 1)
    c2 = set(orders_df[
        (orders_df['order_date_dt'].dt.month == 1) & 
        (orders_df['order_date_dt'].dt.year == 2026)
    ]['customer_id'].unique())
    
    py_metric3 = len(c1 - c2)
    
    # Build validation report list
    metrics = [
        ('Active Users', sql_metric1, py_metric1, 0),
        ('AOV', sql_metric2, py_metric2, 0.1),
        ('Churn', sql_metric3, py_metric3, 0)
    ]
    
    report_rows = []
    for metric_name, sql_val, py_val, tolerance in metrics:
        difference = abs(sql_val - py_val)
        pct_diff = (difference / abs(sql_val)) * 100 if sql_val != 0 else 100.0 if difference != 0 else 0
        
        match = pct_diff <= tolerance
        
        report_rows.append({
            'Metric': metric_name,
            'SQL': sql_val,
            'Python': py_val,
            'Difference': difference,
            'Pct_Difference': round(pct_diff, 2),
            'Tolerance': tolerance,
            'Status': 'PASS' if match else 'FAIL',
            'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
    return pd.DataFrame(report_rows)

def main():
    setup_validation_db()
    
    conn = sqlite3.connect(DB_PATH)
    conn.create_function("MONTH", 1, sqlite_month)
    
    # ----------------- FIRST RUN: BUGGY MONTH-STRIPPING SQL -----------------
    print("\n--- Initial Validation Run (With Year Boundary Drift in SQL) ---")
    
    buggy_churn_sql = """
    SELECT COUNT(DISTINCT c1.customer_id) as churned_customers
    FROM (
        SELECT DISTINCT customer_id
        FROM orders
        WHERE MONTH(order_date) = MONTH('2026-01-15') - 1
          AND order_amount > 0
    ) c1
    LEFT JOIN (
        SELECT DISTINCT customer_id
        FROM orders
        WHERE MONTH(order_date) = MONTH('2026-01-15')
    ) c2 ON c1.customer_id = c2.customer_id
    WHERE c2.customer_id IS NULL;
    """
    
    initial_report = run_validation(conn, buggy_churn_sql)
    print("\nInitial Validation Report:")
    print(initial_report.to_string(index=False))
    
    # Flag failures
    print("\nDiscrepancies found:")
    failures = False
    for idx, row in initial_report.iterrows():
        if row['Status'] == 'FAIL':
            failures = True
            print(f"  [WARNING] {row['Metric']}: SQL={row['SQL']}, Python={row['Python']} ({row['Pct_Difference']}% difference - FAIL)")
        else:
            print(f"  [OK] {row['Metric']}: Match within tolerance - PASS")
            
    if failures:
        print("\n[ALERT] Metric validation failed! Investigating churn calculations...")
        print("Root cause: The buggy SQL churn query evaluates MONTH('2026-01-15') - 1 to month 0, failing to capture December 2025.")
        
    # ----------------- SECOND RUN: YEAR-AWARE SQL QUERY FIX -----------------
    print("\n--- Applying Year-Aware SQL Churn Fix & Re-Running Validation ---")
    
    fixed_churn_sql = """
    SELECT COUNT(DISTINCT c1.customer_id) as churned_customers
    FROM (
        SELECT DISTINCT customer_id
        FROM orders
        WHERE order_date >= date('2026-01-15', 'start of month', '-1 month')
          AND order_date < date('2026-01-15', 'start of month')
          AND order_amount > 0
    ) c1
    LEFT JOIN (
        SELECT DISTINCT customer_id
        FROM orders
        WHERE order_date >= date('2026-01-15', 'start of month')
          AND order_date < date('2026-01-15', 'start of month', '+1 month')
    ) c2 ON c1.customer_id = c2.customer_id
    WHERE c2.customer_id IS NULL;
    """
    
    final_report = run_validation(conn, fixed_churn_sql)
    print("\nFinal Validation Report (After Fix):")
    print(final_report.to_string(index=False))
    
    # Save the final report
    final_report.to_csv('validation_report.csv', index=False)
    print("Saved final metrics validation report to validation_report.csv")
    
    # Assert all pass
    for idx, row in final_report.iterrows():
        assert row['Status'] == 'PASS', f"Metric {row['Metric']} still failing!"
        
    print("\n[VALIDATION SUCCESS] [OK] All metrics validated successfully and match between SQL and Python!")
    
    conn.close()

if __name__ == "__main__":
    main()
