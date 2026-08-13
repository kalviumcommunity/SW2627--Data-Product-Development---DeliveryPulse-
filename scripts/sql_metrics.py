import os
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

DB_PATH = 'data/metrics.db'

def generate_synthetic_db():
    """Generates synthetic database for local validation of SQL metrics."""
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Create tables
    cursor.execute("DROP TABLE IF EXISTS transactions;")
    cursor.execute("DROP TABLE IF EXISTS customers;")
    cursor.execute("DROP TABLE IF EXISTS users;")
    
    cursor.execute("""
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        customer_type TEXT NOT NULL
    );
    """)
    
    cursor.execute("""
    CREATE TABLE transactions (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        transaction_date TEXT NOT NULL,
        amount REAL NOT NULL,
        customer_type TEXT NOT NULL
    );
    """)
    
    cursor.execute("""
    CREATE TABLE users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        email_verified_at TEXT,
        first_purchase_at TEXT
    );
    """)
    
    # 2. Populate customers
    # We will generate 200 customers
    customers = []
    for i in range(1, 201):
        cust_type = np.random.choice(['Enterprise', 'SMB', 'Startup'], p=[0.3, 0.5, 0.2])
        customers.append((i, cust_type))
    cursor.executemany("INSERT INTO customers VALUES (?, ?);", customers)
    
    # 3. Populate transactions
    # Spanning 13 months (from Aug 1, 2025 to Aug 31, 2026) to cover the 12-month trailing filter
    start_date = datetime(2025, 8, 1)
    end_date = datetime(2026, 8, 31)
    
    transactions = []
    order_id = 10001
    
    # Generate random transactions
    current_date = start_date
    while current_date <= end_date:
        # Generate 15-30 transactions per day
        n_tx = np.random.randint(15, 30)
        for _ in range(n_tx):
            cust_id = np.random.randint(1, 201)
            cust_type = next(c[1] for c in customers if c[0] == cust_id)
            amount = round(float(np.random.exponential(150.0) + 10.0), 2)
            
            # Timestamp with random hour/minute
            tx_time = current_date + timedelta(hours=np.random.randint(0, 24), minutes=np.random.randint(0, 60))
            
            transactions.append((
                order_id,
                cust_id,
                tx_time.strftime("%Y-%m-%d %H:%M:%S"),
                amount,
                cust_type
            ))
            order_id += 1
        current_date += timedelta(days=1)
        
    cursor.executemany("INSERT INTO transactions VALUES (?, ?, ?, ?, ?);", transactions)
    
    # 4. Populate users for funnel (90 days trailing)
    # Spanning from May 1, 2026 to Aug 31, 2026
    start_signup = datetime(2026, 5, 1)
    end_signup = datetime(2026, 8, 31)
    
    users = []
    current_date = start_signup
    while current_date <= end_signup:
        # 5 to 15 signups per day
        n_signups = np.random.randint(5, 15)
        for _ in range(n_signups):
            created_at = current_date + timedelta(hours=np.random.randint(0, 24), minutes=np.random.randint(0, 60))
            
            # Email verification prob: 70%
            if np.random.random() < 0.7:
                email_verified_at = (created_at + timedelta(minutes=np.random.randint(2, 120))).strftime("%Y-%m-%d %H:%M:%S")
                # Purchase prob: 40% (only if email verified)
                if np.random.random() < 0.4:
                    first_purchase_at = (datetime.strptime(email_verified_at, "%Y-%m-%d %H:%M:%S") + timedelta(days=np.random.randint(0, 3))).strftime("%Y-%m-%d %H:%M:%S")
                else:
                    first_purchase_at = None
            else:
                email_verified_at = None
                first_purchase_at = None
                
            users.append((
                created_at.strftime("%Y-%m-%d %H:%M:%S"),
                email_verified_at,
                first_purchase_at
            ))
        current_date += timedelta(days=1)
        
    cursor.executemany("INSERT INTO users (created_at, email_verified_at, first_purchase_at) VALUES (?, ?, ?);", users)
    
    conn.commit()
    conn.close()
    print("Synthetic database generated and populated with transaction & signup logs.")

def load_query(query_name):
    """Load SQL query from file."""
    with open(f'queries/{query_name}.sql', 'r') as f:
        return f.read()

def translate_pg_to_sqlite(sql):
    """Translates PostgreSQL-specific syntax in SQL string to standard SQLite syntax."""
    # 1. Replace date truncation casts
    sql = sql.replace("DATE_TRUNC('month', transaction_date)::DATE", "strftime('%Y-%m-01', transaction_date)")
    sql = sql.replace("DATE_TRUNC('month', t.transaction_date)::DATE", "strftime('%Y-%m-01', t.transaction_date)")
    sql = sql.replace("DATE_TRUNC('day', u.created_at)::DATE", "strftime('%Y-%m-%d', u.created_at)")
    
    # 2. Date truncation in group by and order by clauses
    sql = sql.replace("GROUP BY DATE_TRUNC('month', transaction_date)", "GROUP BY strftime('%Y-%m-01', transaction_date)")
    sql = sql.replace("GROUP BY c.customer_type, DATE_TRUNC('month', t.transaction_date)", "GROUP BY c.customer_type, strftime('%Y-%m-01', t.transaction_date)")
    sql = sql.replace("GROUP BY DATE_TRUNC('day', u.created_at)", "GROUP BY strftime('%Y-%m-%d', u.created_at)")
    sql = sql.replace("ORDER BY month DESC", "ORDER BY month DESC")
    sql = sql.replace("ORDER BY signup_date DESC", "ORDER BY signup_date DESC")
    
    # 3. DATE_TRUNC / NOW / INTERVAL functions
    sql = sql.replace("DATE_TRUNC('month', NOW()) - INTERVAL '12 months'", "date('now', 'start of month', '-12 months')")
    sql = sql.replace("u.created_at >= NOW() - INTERVAL '90 days'", "u.created_at >= date('now', '-90 days')")
    
    # 4. FILTER conditional counting replacement (for backward compatibility and robust parser execution)
    sql = sql.replace(
        "COUNT(DISTINCT customer_id) FILTER (WHERE customer_type='Enterprise')",
        "COUNT(DISTINCT CASE WHEN customer_type='Enterprise' THEN customer_id END)"
    )
    sql = sql.replace(
        "COUNT(DISTINCT customer_id) FILTER (WHERE customer_type='SMB')",
        "COUNT(DISTINCT CASE WHEN customer_type='SMB' THEN customer_id END)"
    )
    sql = sql.replace(
        "COUNT(*) FILTER (WHERE u.email_verified_at IS NOT NULL)",
        "COUNT(CASE WHEN u.email_verified_at IS NOT NULL THEN 1 END)"
    )
    sql = sql.replace(
        "COUNT(*) FILTER (WHERE u.first_purchase_at IS NOT NULL)",
        "COUNT(CASE WHEN u.first_purchase_at IS NOT NULL THEN 1 END)"
    )
    
    return sql

def validate_metrics(mau_df, revenue_df, funnel_df):
    """Validate metric computation."""
    
    # Check for nulls
    assert mau_df.isnull().sum().sum() == 0, "MAU has nulls"
    assert revenue_df.isnull().sum().sum() == 0, "Revenue has nulls"
    assert funnel_df.isnull().sum().sum() == 0, "Funnel has nulls"
    
    # Check value ranges
    assert (revenue_df['monthly_revenue'] > 0).all(), "Revenue <= 0"
    assert (funnel_df['conversion_pct'] >= 0).all() and (funnel_df['conversion_pct'] <= 100).all(), "Conversion out of range"
    
    # Check consistency
    for idx, row in revenue_df.iterrows():
        assert row['order_count'] > 0, "Zero orders"
        assert row['monthly_revenue'] > 0, "Zero revenue"
        
    print("\n[VALIDATION SUCCESS] [OK] All metrics validated successfully!")
    return True

def main():
    generate_synthetic_db()
    
    conn = sqlite3.connect(DB_PATH)
    
    # Task 4: Load and execute queries
    print("\n--- Task 4: Execute SQL Queries from Python ---")
    
    mau_query_pg = load_query('monthly_active_users')
    mau_query_sqlite = translate_pg_to_sqlite(mau_query_pg)
    mau = pd.read_sql(mau_query_sqlite, conn)
    print("\nMonthly Active Users (First 5 Rows):")
    print(mau.head())
    
    revenue_query_pg = load_query('revenue_by_segment')
    revenue_query_sqlite = translate_pg_to_sqlite(revenue_query_pg)
    revenue = pd.read_sql(revenue_query_sqlite, conn)
    print("\nRevenue by Segment (First 5 Rows):")
    print(revenue.head())
    
    funnel_query_pg = load_query('conversion_funnel')
    funnel_query_sqlite = translate_pg_to_sqlite(funnel_query_pg)
    funnel = pd.read_sql(funnel_query_sqlite, conn)
    print("\nConversion Funnel (First 5 Rows):")
    print(funnel.head())
    
    # Task 5: Validate metrics
    print("\n--- Task 5: Validate Query Results ---")
    validate_metrics(mau, revenue, funnel)
    
    conn.close()

if __name__ == "__main__":
    main()
