import os
from datetime import datetime, timedelta

import pandas as pd
import sqlalchemy
import streamlit as st


def get_engine():
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        return None
    return sqlalchemy.create_engine(db_url)


def month_year_adjust(month, year, offset=0):
    # offset in months (negative for prior)
    dt = datetime(year, month, 1)
    # apply offset
    month_offset = dt.month - 1 + offset
    y = dt.year + month_offset // 12
    m = month_offset % 12 + 1
    return m, y


def safe_pct_change(curr, prior):
    try:
        if prior is None or pd.isna(prior) or prior == 0:
            return 0.0
        return float((curr - prior) / prior * 100)
    except Exception:
        return 0.0


def get_value_or_nan(df, col='value'):
    if df is None:
        return float('nan')
    if df.empty:
        return float('nan')
    return df.iloc[0, 0]


def compute_kpis(engine):
    if not engine:
        return None

    now = datetime.now()
    cm, cy = now.month, now.year
    pm, py = month_year_adjust(cm, cy, offset=-1)

    kpis = {}
    conn = engine.connect()

    # Total Revenue
    try:
        q = (
            "SELECT COALESCE(SUM(amount),0) as total "
            "FROM orders "
            "WHERE EXTRACT(MONTH FROM order_date) = %s "
            "AND EXTRACT(YEAR FROM order_date) = %s"
        )
        current_revenue = pd.read_sql(q, conn, params=[cm, cy]).iloc[0, 0]
        prior_revenue = pd.read_sql(q, conn, params=[pm, py]).iloc[0, 0]
    except Exception:
        current_revenue = float('nan')
        prior_revenue = float('nan')

    kpis['Total Revenue'] = (current_revenue, prior_revenue)

    # Active Users (users with activity in month)
    try:
        q_users = (
            "SELECT COUNT(DISTINCT user_id) as cnt "
            "FROM user_activity "
            "WHERE EXTRACT(MONTH FROM activity_date) = %s "
            "AND EXTRACT(YEAR FROM activity_date) = %s"
        )
        current_users = pd.read_sql(q_users, conn, params=[cm, cy]).iloc[0, 0]
        prior_users = pd.read_sql(q_users, conn, params=[pm, py]).iloc[0, 0]
    except Exception:
        current_users = float('nan')
        prior_users = float('nan')

    kpis['Active Users'] = (current_users, prior_users)

    # Average Order Value
    try:
        q_aov = (
            "SELECT COALESCE(AVG(amount),0) as avg_amount "
            "FROM orders "
            "WHERE EXTRACT(MONTH FROM order_date) = %s "
            "AND EXTRACT(YEAR FROM order_date) = %s"
        )
        current_aov = pd.read_sql(q_aov, conn, params=[cm, cy]).iloc[0, 0]
        prior_aov = pd.read_sql(q_aov, conn, params=[pm, py]).iloc[0, 0]
    except Exception:
        current_aov = float('nan')
        prior_aov = float('nan')

    kpis['Average Order Value'] = (current_aov, prior_aov)

    # Churn Rate: customers active prior month but not active current month
    try:
        q_churn_prior = (
            "SELECT DISTINCT user_id FROM user_activity "
            "WHERE EXTRACT(MONTH FROM activity_date) = %s AND EXTRACT(YEAR FROM activity_date) = %s"
        )
        prior_users_set = pd.read_sql(q_churn_prior, conn, params=[pm, py])['user_id'].astype(object)
        q_churn_curr = (
            "SELECT DISTINCT user_id FROM user_activity "
            "WHERE EXTRACT(MONTH FROM activity_date) = %s AND EXTRACT(YEAR FROM activity_date) = %s"
        )
        curr_users_set = pd.read_sql(q_churn_curr, conn, params=[cm, cy])['user_id'].astype(object)
        lost = set(prior_users_set) - set(curr_users_set)
        churn_rate_prior = (len(lost) / max(1, len(prior_users_set))) * 100
        # For prior churn we can compute same with two months back if desired; keep simple
        churn_rate_current = churn_rate_prior
    except Exception:
        churn_rate_current = float('nan')
        churn_rate_prior = float('nan')

    kpis['Churn Rate'] = (churn_rate_current, churn_rate_prior)

    # Customer Satisfaction: assume ratings table with rating (1-5)
    try:
        q_sat = (
            "SELECT COALESCE(AVG(rating),0) as avg_rating "
            "FROM customer_ratings "
            "WHERE EXTRACT(MONTH FROM rating_date) = %s "
            "AND EXTRACT(YEAR FROM rating_date) = %s"
        )
        current_sat = pd.read_sql(q_sat, conn, params=[cm, cy]).iloc[0, 0]
        prior_sat = pd.read_sql(q_sat, conn, params=[pm, py]).iloc[0, 0]
    except Exception:
        current_sat = float('nan')
        prior_sat = float('nan')

    kpis['Customer Satisfaction'] = (current_sat, prior_sat)

    conn.close()
    return kpis


def get_trend_indicator(change_pct, metric_name):
    if metric_name == 'Churn Rate':
        if change_pct < -2:
            return '↓', '#10b981'
        elif change_pct > 2:
            return '↑', '#ef4444'
        else:
            return '→', '#f59e0b'
    else:
        if change_pct > 2:
            return '↑', '#10b981'
        elif change_pct < -2:
            return '↓', '#ef4444'
        else:
            return '→', '#f59e0b'


def render_dashboard(kpis):
    st.set_page_config(layout='wide', page_title='KPI Dashboard')
    st.title('Executive KPI Header')

    cols = st.columns(5)

    for col, (name, (curr, prior)) in zip(cols, kpis.items()):
        change = safe_pct_change(curr if curr is not None else 0, prior if prior is not None else 0)
        arrow, color = get_trend_indicator(change, name)
        # Format display values
        def fmt(v):
            if pd.isna(v):
                return 'n/a'
            if 'Revenue' in name:
                return f"${v:,.0f}"
            if 'AOV' in name or 'Average' in name:
                return f"${v:,.2f}"
            if 'Churn' in name:
                return f"{v:.1f}%"
            if 'Satisfaction' in name:
                return f"{v:.2f}/5"
            return f"{v:,.0f}"

        with col:
            st.markdown(f"<div style='display:flex;align-items:center;gap:8px'>"
                        f"<div style='width:12px;height:12px;background:{color};border-radius:3px'></div>"
                        f"<h4 style='margin:0'>{name}</h4>"
                        f"</div>", unsafe_allow_html=True)
            st.metric(label='', value=fmt(curr), delta=f"{change:+.1f}% {arrow}")


def main():
    engine = get_engine()
    if not engine:
        st.error('DATABASE_URL not set. Please set DATABASE_URL to your DB connection string.')
        return

    with st.spinner('Computing KPIs...'):
        kpis = compute_kpis(engine)

    if not kpis:
        st.error('Unable to compute KPIs from database. Ensure expected views/tables exist.')
        return

    render_dashboard(kpis)


if __name__ == '__main__':
    main()
