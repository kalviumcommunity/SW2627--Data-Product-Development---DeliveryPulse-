# Interactive Plotly Charts

This folder contains interactive Plotly HTML exports created by `scripts/visualizations/plotly_interactives.py`.

Files
- `chart1_revenue_trend.html`: Daily revenue trend with unified hover and 7-day moving average.
- `chart2_product_performance.html`: Revenue by product with hover showing revenue, order count, and average order value.
- `chart3_metric_selector.html`: Dropdown selector to switch between Revenue / Profit / Order Count.
- `chart4_marketing_vs_revenue.html`: Interactive scatter of marketing spend vs revenue with zoom and pan.

How to regenerate
-----------------
1. Set `DATABASE_URL` environment variable to your database connection string.
2. Run:
```
python scripts/visualizations/plotly_interactives.py
```

Streamlit integration
---------------------
Run the Streamlit dashboard:
```
streamlit run scripts/visualizations/streamlit_dashboard.py
```
