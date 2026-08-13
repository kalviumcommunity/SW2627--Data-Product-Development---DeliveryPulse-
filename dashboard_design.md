# Dashboard Design Documentation

This document describes the design decisions, layout structure, color choices, and target audiences for the **Business Performance Dashboard**.

---

## 📐 Information Hierarchy Applied

The dashboard layout is structured as an **Information Pyramid** to respect human attention limits and support rapid decision-making:

1. **Level 1 - Status (Top Row)**: 
   - **Elements**: 5 KPI Summary Cards showing Revenue, Active Customers, Average Order Value (AOV), Churn Rate, and Net Promoter Score (NPS).
   - **Business Question Answered**: *"Are we on track today?"* (Scans in 5 seconds; provides instant high-level confidence or warnings).
   
2. **Level 2 - Trends (Middle Section)**:
   - **Elements**: Three line charts showing Monthly Revenue Trend, Customer growth/churn relationship, and Average Order Value trailing trend.
   - **Business Question Answered**: *"Are we getting better or worse over time?"* (Helps users scan trajectory and detect patterns).
   
3. **Level 3 - Segments (Middle-Bottom Section)**:
   - **Elements**: Horizontal bar chart breaking down gross revenue by customer segments (Enterprise, Mid-Market, SMB, and Starter).
   - **Business Question Answered**: *"Which parts of the business are performing best and which need attention?"*
   
4. **Level 4 - Detail (Bottom Section)**:
   - **Elements**: Side-panel selectors (Segment and Date Range), detailed data explorer table, and an export CSV downloader.
   - **Business Question Answered**: *"I found an anomaly, now show me the raw transaction log records."*

---

## 🎨 Design Principles Applied

1. **Progressive Disclosure**:
   - The dashboard opens with high-level KPI cards and trend charts immediately visible. Granular transactional data is hidden by default at the bottom, accessible dynamically through sidebar selectors. This reduces cognitive load for executives while preserving exploration capabilities for analysts.
   
2. **Spatial Organisation**:
   - Organized following the Western F-shaped reading pattern. The absolute most critical business metric (**Revenue**) is placed in the top-left KPI card slot. Less critical metrics (like NPS Score) occupy the far right. Left-hand side layouts hold primary dimensions, while secondary trends flow to the right.
   
3. **Consistent Metaphor**:
   - Green is used universally for success and positive changes (e.g. increase in Revenue, decrease in Churn). Red is reserved for negative indicators (e.g. AOV drops or high-risk warnings). The color rules are learned once and applied across all KPI cards, text deltas, and chart markers.
   
4. **Context Over Numbers**:
   - Every single number is provided with context. KPI cards display period-over-period percentage/absolute changes (deltas). Trend charts incorporate reference lines (e.g. a green dashed target line at $5M for monthly revenue or red dotted trailing annual averages for AOV) so users instantly know if a value is good or bad.

---

## 🎨 Colour Palette

We use a standard, high-contrast, professional palette that aligns with modern visual dashboard designs:
- **Primary**: `#1f77b4` (Sleek Blue) - Highlights main trends, volume charts, and active progress.
- **Secondary**: `#ff7f0e` (Vibrant Orange) - Used for comparison plots, such as churned customers or secondary trend comparisons.
- **Success**: `#2ca02c` (Emerald Green) - Positive indicators, growth metrics, and targets.
- **Danger**: `#d62728` (Crimson Red) - Warning deltas, high-risk churn indicators, and failure markers.

---

## 👥 Target Audience

- **VP of Sales (Primary)**: Daily active user. Scans status cards, looks at the monthly segment breakdowns, and monitors revenue trajectories to adjust sales pipelines.
- **CEO (Secondary)**: Weekly observer. Scans the top Level 1 KPI cards and the revenue trend chart in under 1 minute to check overall health.
- **Data Analysts (Tertiary)**: Exploratory users. Uses Level 4 date range and segment filters to isolate anomalies, and downloads the filtered CSV datasets for deep-dive offline modeling.

---

## 🔌 Data Sources

- **KPI status values**: Programmatically computed and aggregated from database views (like `vw_monthly_revenue` and `vw_active_customers`).
- **Trend charts**: Extracted and compiled from the aggregated daily revenue table (`agg_daily_revenue`).
- **Segment breakdowns**: Extracted from customer segment distributions (`vw_customer_segments`).
