"""
SQL Analytics & Database Integration
Implements: 2.37-2.44 SQL foundations, queries, optimization, and validation
"""

import pandas as pd
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Tuple
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.settings import DATABASE_CONFIG, DATA_DIR


class SQLAnalytics:
    """
    SQL-based analytics engine
    Implements: 2.37 SQL Environment & Database Integration
    """
    
    def __init__(self, db_path: Path = None):
        self.db_path = db_path or DATABASE_CONFIG["path"]
        self.conn = None
    
    def connect(self):
        """Establish database connection"""
        self.conn = sqlite3.connect(self.db_path)
        return self.conn
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def load_data_to_sql(self, df: pd.DataFrame, table_name: str, if_exists='replace'):
        """
        Load DataFrame to SQL database
        Implements: 2.37 SQL Environment & Database Integration
        """
        if not self.conn:
            self.connect()
        
        df.to_sql(table_name, self.conn, if_exists=if_exists, index=False)
        print(f"✓ Loaded {len(df)} records to table: {table_name}")
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """Execute SQL query and return DataFrame"""
        if not self.conn:
            self.connect()
        
        return pd.read_sql_query(query, self.conn)
    
    def get_sla_metrics(self) -> pd.DataFrame:
        """
        Calculate SLA business metrics using SQL
        Implements: 2.38 SQL Business Metrics Query Design
        """
        query = """
        SELECT 
            COUNT(*) as total_orders,
            SUM(sla_violation) as violations,
            ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
            ROUND(100.0 * (COUNT(*) - SUM(sla_violation)) / COUNT(*), 2) as compliance_rate,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
            ROUND(AVG(distance_km), 2) as avg_distance,
            SUM(refund_amount) as total_refunds,
            COUNT(CASE WHEN customer_complaint = 'yes' THEN 1 END) as total_complaints
        FROM deliveries
        """
        return self.execute_query(query)
    
    def get_peak_vs_nonpeak_analysis(self) -> pd.DataFrame:
        """
        Peak hour performance analysis
        Implements: 2.39 SQL Filtering, Grouping & Aggregation
        """
        query = """
        SELECT 
            peak_hour_flag,
            COUNT(*) as order_count,
            SUM(sla_violation) as violations,
            ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
            ROUND(AVG(rider_delay_minutes), 2) as avg_rider_delay,
            ROUND(AVG(restaurant_delay_minutes), 2) as avg_restaurant_delay
        FROM deliveries
        GROUP BY peak_hour_flag
        ORDER BY violation_rate DESC
        """
        return self.execute_query(query)
    
    def get_zone_performance(self) -> pd.DataFrame:
        """
        Zone-wise performance analysis
        Implements: 2.39 SQL Filtering, Grouping & Aggregation
        """
        query = """
        SELECT 
            zone,
            COUNT(*) as total_orders,
            SUM(sla_violation) as violations,
            ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
            ROUND(AVG(distance_km), 2) as avg_distance,
            SUM(refund_amount) as total_refunds
        FROM deliveries
        GROUP BY zone
        HAVING COUNT(*) > 10  -- Only zones with sufficient data
        ORDER BY violation_rate DESC
        """
        return self.execute_query(query)
    
    def get_top_performing_riders(self, limit: int = 10) -> pd.DataFrame:
        """
        Top riders by performance
        Implements: 2.41 SQL Window Functions & Ranking Systems
        """
        query = f"""
        WITH rider_stats AS (
            SELECT 
                rider_name,
                rider_region,
                COUNT(*) as total_deliveries,
                SUM(sla_violation) as violations,
                ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
                ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
                ROUND(AVG(rider_delay_minutes), 2) as avg_delay
            FROM deliveries
            GROUP BY rider_name, rider_region
            HAVING COUNT(*) >= 5  -- Minimum delivery threshold
        )
        SELECT 
            *,
            ROW_NUMBER() OVER (ORDER BY violation_rate ASC) as performance_rank,
            RANK() OVER (PARTITION BY rider_region ORDER BY violation_rate ASC) as regional_rank
        FROM rider_stats
        ORDER BY violation_rate ASC
        LIMIT {limit}
        """
        return self.execute_query(query)
    
    def get_worst_performing_riders(self, limit: int = 10) -> pd.DataFrame:
        """
        Bottom riders by performance
        Implements: 2.41 SQL Window Functions & Ranking Systems
        """
        query = f"""
        WITH rider_stats AS (
            SELECT 
                rider_name,
                rider_region,
                COUNT(*) as total_deliveries,
                SUM(sla_violation) as violations,
                ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
                ROUND(AVG(rider_delay_minutes), 2) as avg_delay
            FROM deliveries
            GROUP BY rider_name, rider_region
            HAVING COUNT(*) >= 5
        )
        SELECT 
            *,
            ROW_NUMBER() OVER (ORDER BY violation_rate DESC) as rank
        FROM rider_stats
        ORDER BY violation_rate DESC
        LIMIT {limit}
        """
        return self.execute_query(query)
    
    def get_hourly_trends(self) -> pd.DataFrame:
        """
        Hourly performance trends
        Implements: 2.31 Time-Series Trend & Rolling Metrics
        """
        query = """
        SELECT 
            CAST(strftime('%H', order_datetime) AS INTEGER) as hour,
            COUNT(*) as order_count,
            SUM(sla_violation) as violations,
            ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time
        FROM deliveries
        GROUP BY hour
        ORDER BY hour
        """
        return self.execute_query(query)
    
    def get_daily_trends(self) -> pd.DataFrame:
        """
        Daily performance trends
        Implements: 2.31 Time-Series Trend & Rolling Metrics
        """
        query = """
        SELECT 
            DATE(order_datetime) as date,
            COUNT(*) as order_count,
            SUM(sla_violation) as violations,
            ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
            SUM(refund_amount) as total_refunds
        FROM deliveries
        GROUP BY date
        ORDER BY date
        """
        return self.execute_query(query)
    
    def get_complaint_root_causes(self) -> pd.DataFrame:
        """
        Root cause analysis for complaints
        Implements: 2.35 Root Cause Investigation Workflow
        """
        query = """
        SELECT 
            complaint_reason,
            COUNT(*) as complaint_count,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) as percentage,
            SUM(sla_violation) as violations,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
            SUM(refund_amount) as total_refunds
        FROM deliveries
        WHERE customer_complaint = 'yes' AND complaint_reason IS NOT NULL
        GROUP BY complaint_reason
        ORDER BY complaint_count DESC
        """
        return self.execute_query(query)
    
    def create_aggregation_views(self):
        """
        Create reusable SQL views for reporting
        Implements: 2.43 SQL Views & Aggregation Layer Design
        """
        if not self.conn:
            self.connect()
        
        cursor = self.conn.cursor()
        
        # Daily summary view
        cursor.execute("""
        CREATE VIEW IF NOT EXISTS v_daily_summary AS
        SELECT 
            DATE(order_datetime) as date,
            zone,
            peak_hour_flag,
            COUNT(*) as order_count,
            SUM(sla_violation) as violations,
            ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
            SUM(refund_amount) as total_refunds
        FROM deliveries
        GROUP BY date, zone, peak_hour_flag
        """)
        
        # Rider performance view
        cursor.execute("""
        CREATE VIEW IF NOT EXISTS v_rider_performance AS
        SELECT 
            rider_name,
            rider_region,
            COUNT(*) as total_deliveries,
            SUM(sla_violation) as violations,
            ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
            ROUND(AVG(rider_delay_minutes), 2) as avg_delay,
            ROUND(AVG(distance_km), 2) as avg_distance
        FROM deliveries
        GROUP BY rider_name, rider_region
        """)
        
        # Zone performance view
        cursor.execute("""
        CREATE VIEW IF NOT EXISTS v_zone_performance AS
        SELECT 
            zone,
            COUNT(*) as total_orders,
            SUM(sla_violation) as violations,
            ROUND(100.0 * SUM(sla_violation) / COUNT(*), 2) as violation_rate,
            ROUND(AVG(delivery_minutes), 2) as avg_delivery_time,
            ROUND(AVG(distance_km), 2) as avg_distance
        FROM deliveries
        GROUP BY zone
        """)
        
        self.conn.commit()
        print("✓ Created SQL aggregation views")
    
    def validate_sql_vs_pandas(self, df: pd.DataFrame) -> Dict[str, bool]:
        """
        Validate SQL results against Pandas calculations
        Implements: 2.44 SQL-Based Insight Validation
        """
        validation_results = {}
        
        # Get SQL metrics
        sql_metrics = self.get_sla_metrics()
        
        # Calculate with Pandas
        pandas_metrics = {
            "total_orders": len(df),
            "violations": df['sla_violation'].sum(),
            "violation_rate": round(df['sla_violation'].mean() * 100, 2),
            "avg_delivery_time": round(df['delivery_minutes'].mean(), 2)
        }
        
        # Compare with tolerance
        tolerance = 0.01
        
        validation_results["total_orders"] = abs(
            sql_metrics['total_orders'].values[0] - pandas_metrics['total_orders']
        ) < tolerance
        
        validation_results["violations"] = abs(
            sql_metrics['violations'].values[0] - pandas_metrics['violations']
        ) < tolerance
        
        validation_results["violation_rate"] = abs(
            sql_metrics['violation_rate'].values[0] - pandas_metrics['violation_rate']
        ) < tolerance
        
        return validation_results


def initialize_database(df: pd.DataFrame, db_path: Path = None):
    """
    Initialize SQL database with delivery data
    Implements: 2.37 SQL Environment & Database Integration
    """
    print(f"\n{'='*70}")
    print("SQL DATABASE INITIALIZATION")
    print(f"{'='*70}\n")
    
    sql = SQLAnalytics(db_path)
    sql.connect()
    
    # Load main table
    sql.load_data_to_sql(df, 'deliveries')
    
    # Create views
    sql.create_aggregation_views()
    
    # Validate
    validation = sql.validate_sql_vs_pandas(df)
    print(f"\nSQL vs Pandas Validation:")
    for metric, passed in validation.items():
        status = "✓" if passed else "✗"
        print(f"  {status} {metric}: {'PASS' if passed else 'FAIL'}")
    
    sql.close()
    print(f"\n{'='*70}\n")
    
    return sql


if __name__ == "__main__":
    from config.settings import RAW_DATA_DIR
    
    # Load data
    df = pd.read_csv(RAW_DATA_DIR / "deliverypulse_raw.csv")
    df['order_datetime'] = pd.to_datetime(df['order_datetime'])
    
    # Initialize database
    sql = initialize_database(df)
