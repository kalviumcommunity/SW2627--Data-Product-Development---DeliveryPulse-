# KPI Sources and Lineage

This document lists the canonical sources for the five KPI cards rendered by `scripts/visualizations/kpi_dashboard.py`.

## 1. Total Revenue
- Source view/table: `orders`
- Query: SUM(amount) filtered by month/year on `order_date`.
- Validation: Aggregation against `vw_daily_revenue` (if available) and reconciled with finance extracts.

## 2. Active Users
- Source view/table: `user_activity` (one row per activity event)
- Query: COUNT(DISTINCT user_id) filtered by month/year on `activity_date`.
- Validation: Cross-check with `vw_active_users` and authentication logs.

## 3. Average Order Value (AOV)
- Source view/table: `orders`
- Query: AVG(amount) filtered by month/year on `order_date`.
- Validation: Cross-validate with `vw_orders` aggregated outputs.

## 4. Churn Rate
- Source view/table: `user_activity`
- Definition: % of users active in the prior month who had no activity in the current month.
- Query: user_id sets for prior/current month used to compute lost users / prior_user_count.
- Validation: Spot-check with cohort analysis tables.

## 5. Customer Satisfaction
- Source view/table: `customer_ratings` (one row per rating)
- Query: AVG(rating) filtered by month/year on `rating_date`.
- Validation: Compare with survey exports and service desk CSAT.

## Notes
- The dashboard script expects `DATABASE_URL` to be set in the environment and readable by SQLAlchemy.
- If any of the expected tables/views are not present, the script will show `n/a` for affected KPIs and return an error message in Streamlit.
- All queries are date-based and compute prior-period comparisons automatically (no hardcoded dates).

## How to run locally

1. Set `DATABASE_URL` environment variable to a SQLAlchemy-compatible connection string.
2. Run:

```bash
streamlit run scripts/visualizations/kpi_dashboard.py
```

3. Open the Streamlit UI at the printed local URL.
