import os
import sqlite3
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta

DB_PATH = 'data/insights.db'

def sqlite_datediff(d1, d2):
    """Custom SQLite function to mimic DATEDIFF(date1, date2)."""
    if not d1 or not d2:
        return None
    try:
        # Extract date parts if timestamp strings are passed
        d1_clean = d1.split()[0] if isinstance(d1, str) else str(d1)
        d2_clean = d2.split()[0] if isinstance(d2, str) else str(d2)
        
        # Try multiple formats
        for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
            try:
                date1 = datetime.strptime(d1_clean, fmt)
                break
            except ValueError:
                continue
        else:
            return 0
            
        for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
            try:
                date2 = datetime.strptime(d2_clean, fmt)
                break
            except ValueError:
                continue
        else:
            return 0
            
        return (date1 - date2).days
    except Exception:
        return 0

def translate_sql_to_sqlite(sql):
    """Translates MySQL/PostgreSQL SQL syntax to SQLite-compatible SQL."""
    # Convert date intervals
    sql = sql.replace("CURRENT_DATE - INTERVAL 30 DAY", "date('now', '-30 days')")
    sql = sql.replace("CURRENT_DATE - INTERVAL 90 DAY", "date('now', '-90 days')")
    sql = sql.replace("CURRENT_DATE", "date('now')")
    return sql

def setup_synthetic_db():
    """Sets up synthetic tables and data inside SQLite."""
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Clean existing tables and views
    cursor.execute("DROP VIEW IF EXISTS vw_active_customers;")
    cursor.execute("DROP VIEW IF EXISTS vw_product_performance;")
    cursor.execute("DROP TABLE IF EXISTS agg_daily_metrics;")
    cursor.execute("DROP TABLE IF EXISTS orders;")
    cursor.execute("DROP TABLE IF EXISTS customers;")
    cursor.execute("DROP TABLE IF EXISTS products;")
    
    # 2. Create tables
    cursor.execute("""
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        customer_name TEXT NOT NULL,
        segment TEXT NOT NULL,
        deleted_at TEXT
    );
    """)
    
    cursor.execute("""
    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL
    );
    """)
    
    cursor.execute("""
    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        order_amount REAL NOT NULL,
        order_date TEXT NOT NULL,
        FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY(product_id) REFERENCES products(product_id)
    );
    """)
    
    # 3. Populate tables
    # Customers
    cust_data = [
        (1, "Alpha Corp", "Enterprise", None),
        (2, "Beta LLC", "Mid-Market", None),
        (3, "Gamma Tech", "SMB", None),
        (4, "Delta Inc", "Enterprise", None),
        (5, "Epsilon Co", "Starter", None),
        (6, "Zeta Systems", "SMB", "2024-05-10"), # Deleted customer
        (7, "Eta Services", "Mid-Market", None),
        (8, "Theta Lab", "Starter", None)
    ]
    cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?);", cust_data)
    
    # Products
    prod_data = [
        (101, "SaaS Platform Subscription", "Software"),
        (102, "Cloud Hosting Service", "Infrastructure"),
        (103, "Premium API Access", "Software"),
        (104, "Technical Consulting Block", "Services")
    ]
    cursor.executemany("INSERT INTO products VALUES (?, ?, ?);", prod_data)
    
    # Orders (spanning past 120 days)
    np.random.seed(123)
    order_id = 10001
    orders = []
    
    # Generate daily orders for the last 120 days
    today = datetime.now()
    for day_offset in range(120):
        order_date = (today - timedelta(days=day_offset)).strftime("%Y-%m-%d")
        
        # 1 to 5 orders per day
        num_orders = np.random.randint(1, 6)
        for _ in range(num_orders):
            cust_id = np.random.choice([1, 2, 3, 4, 5, 7, 8])
            prod_id = np.random.choice([101, 102, 103, 104])
            amount = round(float(np.random.exponential(200) + 20), 2)
            
            orders.append((
                order_id,
                int(cust_id),
                int(prod_id),
                amount,
                order_date
            ))
            order_id += 1
            
    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?);", orders)
    
    conn.commit()
    conn.close()
    print("Synthetic database initialized at data/insights.db with customers, products, and orders.")

def load_sql_definition(path):
    with open(path, 'r') as f:
        return f.read()

def main():
    setup_synthetic_db()
    
    # Connect and register custom function
    conn = sqlite3.connect(DB_PATH)
    conn.create_function("DATEDIFF", 2, sqlite_datediff)
    cursor = conn.cursor()
    
    # Task 1: Create views
    print("\n--- Task 1: Creating SQL Views ---")
    
    vw1_sql_pg = load_sql_definition('database/views/vw_active_customers.sql')
    vw1_sql_sqlite = translate_sql_to_sqlite(vw1_sql_pg)
    cursor.execute(vw1_sql_sqlite)
    print("Created SQL View: vw_active_customers")
    
    vw2_sql_pg = load_sql_definition('database/views/vw_product_performance.sql')
    vw2_sql_sqlite = translate_sql_to_sqlite(vw2_sql_pg)
    cursor.execute(vw2_sql_sqlite)
    print("Created SQL View: vw_product_performance")
    
    # Task 2: Create pre-aggregated metrics table and populate it
    print("\n--- Task 2: Creating Pre-Aggregated Table ---")
    
    agg_sql_pg = load_sql_definition('database/aggregations/agg_daily_metrics.sql')
    # Split create table and populate sql statements
    statements = [stmt.strip() for stmt in agg_sql_pg.split(';') if stmt.strip()]
    
    create_table_sqlite = translate_sql_to_sqlite(statements[0])
    cursor.execute(create_table_sqlite)
    print("Created table: agg_daily_metrics")
    
    populate_sqlite = translate_sql_to_sqlite(statements[1])
    cursor.execute(populate_sqlite)
    print("Populated table agg_daily_metrics with aggregated values.")
    
    conn.commit()
    
    # Verify agg_daily_metrics
    agg_data = pd.read_sql("SELECT * FROM agg_daily_metrics ORDER BY aggregation_date DESC LIMIT 5", conn)
    print("\nPre-Aggregated Metrics (First 5 rows):")
    print(agg_data)
    
    # Demonstrate execution speed comparison
    print("\nDemonstrating performance speed of pre-aggregated query:")
    start_time = time.time()
    result = pd.read_sql("SELECT metric_name, SUM(metric_value) FROM agg_daily_metrics GROUP BY metric_name", conn)
    elapsed = time.time() - start_time
    print(f"Pre-aggregated Query Elapsed: {elapsed * 1000:.2f}ms")
    
    # Task 3: Query views and tables
    print("\n--- Task 3: Querying the clean data layer ---")
    
    active_cust_df = pd.read_sql("""
        SELECT 
            customer_id, 
            customer_name, 
            revenue_30d,
            days_since_order
        FROM vw_active_customers
        WHERE days_since_order <= 30
        ORDER BY revenue_30d DESC
        LIMIT 5
    """, conn)
    print("\nActive Customers in last 30 days (First 5):")
    print(active_cust_df)
    
    product_perf_df = pd.read_sql("""
        SELECT * FROM vw_product_performance
        ORDER BY total_revenue DESC
        LIMIT 5
    """, conn)
    print("\nProduct Performance (First 5):")
    print(product_perf_df)
    
    agg_result = pd.read_sql("""
        SELECT 
            aggregation_date,
            metric_name,
            metric_value
        FROM agg_daily_metrics
        ORDER BY aggregation_date DESC
        LIMIT 5
    """, conn)
    print("\nDaily Aggregated Metrics (First 5):")
    print(agg_result)
    
    active_by_segment = pd.read_sql("""
        SELECT 
            segment,
            COUNT(*) as customer_count,
            SUM(revenue_30d) as total_segment_revenue,
            AVG(revenue_30d) as avg_customer_revenue
        FROM vw_active_customers
        GROUP BY segment
        ORDER BY total_segment_revenue DESC
    """, conn)
    print("\nActive Revenue Summary by Segment:")
    print(active_by_segment)
    
    conn.close()

if __name__ == "__main__":
    main()
