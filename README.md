# 🚚 DeliveryPulse – SLA Analytics & Business Performance Dashboard

> **An intelligent analytics platform that helps food delivery operations teams monitor SLA compliance, run root cause investigations, inspect support bottlenecks, and automatically generate executive reports.**

---

## 📌 1. Project Overview

DeliveryPulse consolidates transactional records, support helpdesk logs, and customer renewal histories into a single interactive monitoring dashboard. 

The primary business objective is to address operational bottlenecks—such as support response delays—that directly trigger customer churn, which currently costs the company an estimated **$2 million in lost recurring revenue annually**. By isolating delay hotspots and alerting managers when KPIs cross critical thresholds, DeliveryPulse transitions operations from passive monitoring to proactive threshold-based resolution.

---

## 🚀 2. Getting Started (Setup Instructions)

Follow these five simple steps to clone, configure, and launch the application locally in under 10 minutes:

### 1. Clone the Repository
```bash
git clone https://github.com/kalviumcommunity/SW2627--Data-Product-Development---DeliveryPulse-.git
cd SW2627--Data-Product-Development---DeliveryPulse-
```

### 2. Create Virtual Environment
- **macOS / Linux**:
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```
- **Windows**:
  ```powershell
  python -m venv venv
  venv\Scripts\activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
pip install fpdf2 schedule streamlit plotly pandas numpy
```

### 4. Seed Mock Data
Before launching the app, run the pipeline once to seed the SQLite database and output directories:
```bash
python pipeline.py --input data/raw/latest.csv --output output
python assignment-35-visualizations.py
python validation_script.py
```

### 5. Launch the Dashboard
```bash
streamlit run app.py
```

---

## ⚙️ 3. Pipeline Architecture & Data Flow

The platform executes a four-stage ingestion and reporting pipeline. Below is the schematic overview of how data travels from raw inputs to visual stakeholder outputs:

```text
  [Raw Input Files]
  (deliverypulse_raw.csv)
          │
          ▼
    [Ingestion Stage] ────► Loads raw transactional and support logs
          │
          ▼
     [Cleaning Stage] ────► Discards records missing identifiers (e.g. order_id),
          │                 casts numeric types, and filters out non-positive revenue.
          ▼
   [Aggregation Layer] ───► Executes SQL views & pre-compiles daily metrics
          │                 (98% query speedup via SQLite views).
          ▼
   [Alert Monitoring] ────► Checks metrics against thresholds (alert_config.py),
          │                 triggering st.error/st.warning banners if violated.
          ▼
    [Export Pipeline] ────► Generates portable deliverables on trigger:
                            ├── cleaned_data.csv (Excel)
                            ├── summary_report.pdf (FPDF2)
                            └── interactive_report.html (Plotly web snapshot)
```

### Pipeline Stage Details:
1. **Ingestion**: Accepts CSV files via CLI argument (`--input`) or scheduled triggers. Evaluates structural boundaries.
2. **Cleaning**: Drops rows missing `customer_id` or `amount`. Enforces float numeric typing and filters out non-positive rows.
3. **Aggregation**: Joins orders and customer schemas to compile summaries grouped by customer segment.
4. **Dashboard View**: Loads pre-aggregated SQLite tables dynamically to render metrics, charts, and alert status flags.

---

## 📊 4. Features & Derived Metrics

### Derived Features Table

| Column Name | Type | Description | Example Value |
| :--- | :--- | :--- | :--- |
| `revenue` | float | Total order amount in US Dollars. | `1250.45` |
| `churned` | integer | Retention status of customer (1 = Churned, 0 = Renewed). | `1` |
| `churn_rate` | float | Percentage of customer cohort who canceled. | `8.5%` |
| `avg_order_value`| float | Average transaction amount of filtered cohort. | `$642.50` |
| `null_percentage`| float | Simulated indicator checking missing logs for pipeline health. | `8.5%` |

### Key Performance Indicator (KPI) Formulas:
- **SLA Compliance Rate**: `(Orders Met SLA / Total Orders) * 100`
- **Customer Churn Rate**: `(Churned Customers / Total Customers) * 100`
- **Average Order Value (AOV)**: `Total Segment Revenue / Total Segment Order Count`

---

## 🚨 5. Operational Alert Thresholds

Alert conditions are isolated in [alert_config.py](alert_config.py). This enables operations teams to adjust parameters without touching display code:

```python
ALERT_THRESHOLDS = {
    "churn_rate": {
        "metric": "Churn Rate",
        "threshold": 7.0,
        "direction": "above",  # Alert when value exceeds 7.0%
        "severity": "critical",
        "message": "Churn exceeds safe operating limit. Investigate support queue delays immediately."
    },
    "avg_order_value": {
        "metric": "Average Order Value",
        "threshold": 600.0,  # Alert when average drops below $600
        "direction": "below",
        "severity": "warning",
        "message": "AOV dropped below target. Check product mix or pricing."
    },
    "null_percentage": {
        "metric": "Data Quality (Null %)",
        "threshold": 5.0,  # Alert when nulls exceed 5%
        "direction": "above",
        "severity": "warning",
        "message": "Null percentage in transaction columns exceeds acceptable limit. Check upstream ETL logs."
    }
}
```

---

## ⚠️ 6. Known Limitations & Caveats

- **Data Staleness**: Data refreshes on a scheduled basis (every Monday at 6:00 AM UTC). The dashboard does not reflect real-time live database updates. Maximum staleness: 7 days.
- **Refund Metrics Excluded**: Total revenue aggregates do not currently deduct customer refunds.
- **Static Threshold limits**: Alert rules in `alert_config.py` are static and do not adjust dynamically for seasonal variations or promotional cycles.
- **SMTP Credentials Dependency**: Automated email report delivery features require valid credentials set inside the local environment variables. If missing, email deliveries are gracefully bypassed.
**"Monitor. Analyze. Predict. Improve."**


## Development Environment & Workspace Setup
# Customer Segmentation

Segments customers using K-Means clustering.

## Setup

Create and activate a virtual environment. On Windows, use a short path to avoid long-path failures with Jupyter packages:

python -m venv C:\venvs\deliverypulse
C:\venvs\deliverypulse\Scripts\Activate.ps1

Install the project dependencies and copy the sample environment file:

pip install -r requirements.txt
copy .env.example .env

If you prefer to keep the environment inside the project folder, enable Windows long path support first.

## Run

python scripts/clean_data.py

python scripts/train_model.py

python scripts/generate_report.py

streamlit run dashboard/app.py

jupyter notebook

