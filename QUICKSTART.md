# 🚀 DeliveryPulse - Quick Start Guide

## Problem Statement
A fast-growing food delivery company stores delivery logs, rider assignment history, customer complaints, and refund records across disconnected systems, but operations teams still cannot identify which delivery patterns consistently lead to SLA violations during peak hours.

## Solution
**DeliveryPulse Dashboard** - An interactive analytics platform that consolidates delivery data and identifies SLA violation patterns during peak hours.

---

## 📦 Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Dashboard
```bash
streamlit run dashboard/app.py
```

Or:
```bash
python -m streamlit run dashboard/app.py
```

### 3. Open in Browser
The dashboard will automatically open at:
- **Local URL:** http://localhost:8501

---

## 📊 Dashboard Features

### Key Sections:
1. **📈 SLA Violation Analysis**
   - Daily violation trends
   - Peak vs non-peak comparison
   - Root cause analysis (rider delays, restaurant delays, distance)

2. **⏰ Peak Hour Patterns** (Solves the core problem!)
   - Hourly violation heatmap
   - Day × Hour pattern analysis
   - Top 5 problematic hours identified

3. **🗺️ Zone & Region Analysis**
   - Geographic violation patterns
   - Zone performance metrics
   - Regional comparisons

4. **🚴 Rider Performance**
   - Rider-level violation analysis
   - Performance rankings
   - Delay distribution analysis

5. **💰 Customer Complaints & Refunds**
   - Complaint correlation with violations
   - Refund analysis
   - Financial impact tracking

### Interactive Filters:
- Date range selection
- Zone filtering
- Peak hour vs non-peak toggle
- Rider region selection

---

## 📁 Project Structure

```
DeliveryPulse/
│
├── dashboard/
│   └── app.py                      # Main Streamlit dashboard
│
├── data/
│   └── raw/
│       ├── deliverypulse_raw.csv   # Main dataset (10,000 records)
│       ├── deliverypulse_dataset.csv
│       └── customers.csv
│
├── scripts/                         # Data processing scripts
│   ├── delivery_workflow.py        # Main workflow
│   ├── handle_missing.py           # Missing value handling
│   ├── profile_data.py             # Data quality profiling
│   ├── deduplicate_data.py         # Duplicate removal
│   ├── feature_engineering.py      # Feature creation
│   └── [... other analysis scripts]
│
├── docs/
│   ├── DATA_DICTIONARY.md          # Data documentation
│   └── data_dictionary.csv
│
├── requirements.txt                 # Python dependencies
├── README.md                        # Full documentation
└── QUICKSTART.md                    # This file
```

---

## 🎯 Key Insights Provided

The dashboard automatically identifies:
1. **Which specific hours have highest SLA violation rates**
2. **Which days of the week are most problematic**
3. **Which delivery zones consistently underperform**
4. **Peak hour vs non-peak hour performance gaps**
5. **Root causes: rider delays, restaurant delays, or distance**
6. **Critical alerts when violations exceed thresholds**

---

## 💡 Usage Tips

1. **Start with "Peak Hour Patterns" tab** to see the heatmap visualization
2. **Use date filters** to analyze specific time periods
3. **Filter by peak hours** to focus on the core problem
4. **Check Zone Analysis** to identify geographic hotspots
5. **Review Rider Performance** to identify training needs

---

## 📊 Dataset Information

- **Source:** `data/raw/deliverypulse_raw.csv`
- **Records:** 10,000 delivery transactions
- **Date Range:** July 2026
- **Columns:** 25 fields including:
  - Order details (ID, datetime, customer, restaurant)
  - Delivery metrics (time, distance, zone, SLA status)
  - Delays (rider delay, restaurant delay)
  - Feedback (complaints, refunds)
  - Context (peak hour flag, payment method)

---

## 🔧 Running Data Processing Scripts

If you need to reprocess data:

```bash
# Main delivery workflow
python scripts/delivery_workflow.py

# Handle missing values
python scripts/handle_missing.py

# Profile data quality
python scripts/profile_data.py

# Feature engineering
python scripts/feature_engineering.py
```

---

## 📈 Expected Outcomes

Using this dashboard, operations teams can:
- ✅ Identify exact peak hours causing SLA violations
- ✅ Pinpoint geographic zones needing attention
- ✅ Track rider performance and training needs
- ✅ Correlate complaints with operational issues
- ✅ Make data-driven decisions to improve SLA compliance
- ✅ Reduce delivery delays and customer refunds

---

## 🆘 Troubleshooting

### Dashboard won't start?
```bash
# Make sure dependencies are installed
pip install -r requirements.txt

# Try running with Python module flag
python -m streamlit run dashboard/app.py
```

### Module not found errors?
```bash
# Install missing module
pip install [module-name]

# Or reinstall all requirements
pip install -r requirements.txt --force-reinstall
```

### Data not loading?
- Ensure `data/raw/deliverypulse_raw.csv` exists
- Check file path in dashboard/app.py (line 60)

---

## 📞 Support

For issues or questions:
1. Check the full README.md
2. Review DATA_DICTIONARY.md for data details
3. Check TEAM_WORKFLOW.md for contribution guidelines

---

**Monitor. Analyze. Predict. Improve.** 🚚
