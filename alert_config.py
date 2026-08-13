# alert_config.py

ALERT_THRESHOLDS = {
    "churn_rate": {
        "metric": "Churn Rate",
        "threshold": 7.0,
        "direction": "above",  # Alert when value is above threshold
        "severity": "critical",
        "message": "Churn exceeds safe operating limit. Investigate support queue delays immediately."
    },
    "avg_order_value": {
        "metric": "Average Order Value",
        "threshold": 600.0,  # Alert when value drops below threshold
        "direction": "below",
        "severity": "warning",
        "message": "AOV dropped below target. Check product mix, packaging, or marketing pricing structures."
    },
    "null_percentage": {
        "metric": "Data Quality (Null %)",
        "threshold": 5.0,  # Alert when value goes above threshold
        "direction": "above",
        "severity": "warning",
        "message": "Null percentage in transaction columns exceeds acceptable limit. Check upstream ETL pipeline logs."
    }
}
