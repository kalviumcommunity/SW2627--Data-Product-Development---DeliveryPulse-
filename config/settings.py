"""
Configuration settings for DeliveryPulse Data Product
Implements: 2.11 Development Environment & Workspace Setup
"""

from pathlib import Path
import os

# Base directories
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
OUTPUT_DIR = BASE_DIR / "output"
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

# Database configuration (2.37 SQL Environment & Database Integration)
DATABASE_CONFIG = {
    "type": "sqlite",
    "path": DATA_DIR / "deliverypulse.db",
    "echo": False
}

# KPI Thresholds (2.34 KPI Definition & Business Metric Design)
KPI_THRESHOLDS = {
    "sla_compliance_target": 95.0,  # Target SLA compliance %
    "sla_warning": 90.0,  # Warning threshold
    "sla_critical": 85.0,  # Critical threshold
    "avg_delivery_target": 25.0,  # Target avg delivery time (minutes)
    "peak_violation_alert": 10.0,  # Alert if peak violations > 10%
    "rider_delay_acceptable": 5.0,  # Acceptable rider delay (minutes)
    "restaurant_delay_acceptable": 3.0,  # Acceptable restaurant delay
}

# Alert Configuration (2.56 Alert Monitoring & Metric Threshold Detection)
ALERT_CONFIG = {
    "enabled": True,
    "severity_levels": ["INFO", "WARNING", "CRITICAL"],
    "notification_email": os.getenv("ALERT_EMAIL", "ops@deliverypulse.com")
}

# Data Quality Rules (2.24 Data Consistency & Validation Rules)
VALIDATION_RULES = {
    "required_columns": [
        "order_id", "order_datetime", "delivery_minutes", 
        "distance_km", "sla_violation", "zone"
    ],
    "numeric_ranges": {
        "delivery_minutes": (0, 120),
        "distance_km": (0, 50),
        "rider_delay_minutes": (0, 60),
        "restaurant_delay_minutes": (0, 60),
        "refund_amount": (0, 1000)
    },
    "categorical_values": {
        "zone": ["North", "South", "East", "West"],
        "peak_hour_flag": ["yes", "no"],
        "customer_complaint": ["yes", "no"]
    }
}

# Feature Engineering Config (2.26 Feature Engineering & Derived Business Columns)
FEATURE_CONFIG = {
    "delay_buckets": {
        "bins": [-1, 5, 10, float("inf")],
        "labels": ["low", "medium", "high"]
    },
    "delivery_time_buckets": {
        "bins": [0, 20, 30, 45, float("inf")],
        "labels": ["fast", "normal", "slow", "very_slow"]
    },
    "distance_buckets": {
        "bins": [0, 3, 5, 10, float("inf")],
        "labels": ["near", "medium", "far", "very_far"]
    }
}

# Streamlit Configuration (2.51 Streamlit App Structure & Navigation)
STREAMLIT_CONFIG = {
    "page_title": "DeliveryPulse - SLA Analytics",
    "page_icon": "🚚",
    "layout": "wide",
    "cache_ttl": 300  # Cache data for 5 minutes
}

# Export Configuration (2.50 Insight Export & Report Generation)
EXPORT_CONFIG = {
    "formats": ["csv", "xlsx", "json"],
    "timestamp_format": "%Y%m%d_%H%M%S",
    "include_metadata": True
}

# Email Configuration (2.57 Insight Sharing & Email Report Integration)
EMAIL_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "sender_email": os.getenv("SENDER_EMAIL", ""),
    "sender_password": os.getenv("SENDER_PASSWORD", ""),
    "use_tls": True
}

# Logging Configuration (2.58 Automated Data Pipeline Execution)
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": LOGS_DIR / "deliverypulse.log",
    "max_bytes": 10485760,  # 10MB
    "backup_count": 5
}

# Create directories if they don't exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, 
                  OUTPUT_DIR, REPORTS_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
