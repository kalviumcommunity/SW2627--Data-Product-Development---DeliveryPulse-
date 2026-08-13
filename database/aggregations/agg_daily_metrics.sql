-- Table: agg_daily_metrics
-- Purpose: Pre-aggregate order revenue and row counts daily to accelerate dashboards
-- Business metric: Daily total revenue and order volume
-- Refresh Strategy: Daily full refresh (TRUNCATE & INSERT)
-- Used by: Executive summary dashboard, historical revenue reporting
-- 
-- Columns:
--   aggregation_date: Calendar date of aggregation
--   metric_name: Classification name of the aggregated metric (e.g. 'total_revenue')
--   metric_value: Summarized value of the metric
--   row_count: Number of raw transaction records aggregated for validation
--   updated_at: Timestamp indicating when the aggregation ran

CREATE TABLE agg_daily_metrics (
    aggregation_date DATE,
    metric_name VARCHAR(100),
    metric_value NUMERIC,
    row_count INTEGER,
    updated_at TIMESTAMP
);

-- Ingestion Query:
INSERT INTO agg_daily_metrics
SELECT 
    DATE(o.order_date) as aggregation_date,
    'total_revenue' as metric_name,
    SUM(o.order_amount) as metric_value,
    COUNT(*) as row_count,
    CURRENT_TIMESTAMP as updated_at
FROM orders o
GROUP BY DATE(o.order_date);
