# Analysis Visualizations

This directory contains the five core data visualizations representing different business performance dimensions, generated using high-fidelity Matplotlib patterns.

---

## Chart 1: Revenue by Product Line
- **Filename**: [chart1_revenue_by_product.png](chart1_revenue_by_product.png)
- **Type**: Horizontal Bar Chart
- **Question**: Which product line generates the most revenue?
- **Key Insight**: SaaS Subscriptions is our primary revenue driver, contributing over 40% of trailing 90-day gross revenue ($496.2K).
- **Annotation**: Highlights SaaS Subscriptions as the top performer with a visual label indicating it holds a 41.2% revenue share.

---

## Chart 2: Revenue Trend
- **Filename**: [chart2_revenue_trend.png](chart2_revenue_trend.png)
- **Type**: Multi-Line Chart (Time Series)
- **Question**: How has monthly revenue changed over the last 12 months across product segments?
- **Key Insight**: Trailing revenue shows a steady growth trajectory, with SaaS Subscriptions and Cloud Infrastructure consistently exceeding monthly revenue targets.
- **Annotation**: Marks the seasonal "August Dip" slowdown. Includes a horizontal dashed target line at $100K to provide performance context.

---

## Chart 3: Order Value Distribution
- **Filename**: [chart3_order_value_distribution.png](chart3_order_value_distribution.png)
- **Type**: Distribution Histogram (Binned)
- **Question**: What is the typical range of order amounts?
- **Key Insight**: Customer spending exhibits a distinct bimodal distribution: a high volume of small-ticket consumer orders ($30 - $90) and a lower volume of enterprise contract orders ($450 - $650).
- **Annotation**: Explicitly labels both the "Consumer Peak" and the "Enterprise Peak" to illustrate that averages (like AOV) hide the true distribution structure.

---

## Chart 4: Revenue Composition
- **Filename**: [chart4_revenue_composition.png](chart4_revenue_composition.png)
- **Type**: Stacked Bar Chart (Part-to-Whole)
- **Question**: How has the product composition of revenue evolved quarterly?
- **Key Insight**: While SaaS revenue expands continuously, consulting services revenue remains flat, signifying a successful transition to product-led growth.
- **Annotation**: Places an indicator highlighting that SaaS subscriptions grew to occupy more than 40% of total composition by Q4.

---

## Chart 5: Spend vs. Revenue (Correlation)
- **Filename**: [chart5_marketing_vs_revenue.png](chart5_marketing_vs_revenue.png)
- **Type**: Correlation Scatter Plot with Regression Trend Line
- **Question**: Is there a correlation between marketing campaign spend and generated revenue?
- **Key Insight**: We observe a strong positive correlation (overall Pearson correlation r = 0.72) indicating that marketing spend effectively scales revenue.
- **Annotation**:
  - Highlights a **Viral Success Outlier** (Campaign 42: low spend, high return).
  - Highlights an **Inefficient Campaign Outlier** (Campaign 41: high spend, low return).
  - Adds a regression trend line highlighting standard campaign ROI (2.73x).
