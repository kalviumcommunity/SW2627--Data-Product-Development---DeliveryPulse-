import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, date
from alert_config import ALERT_THRESHOLDS

# 1. Page Configuration
st.set_page_config(layout='wide', page_title='Interactive Analytics Dashboard')

st.title('📊 Interactive Business Performance Dashboard')
st.markdown("Use the sidebar widgets to slice, filter, and analyze transactional performance reactively.")

# 2. In-Memory Mock Data Generation
@st.cache_data
def load_transaction_data():
    """Generates 1,000 synthetic transaction records for dashboard filtering."""
    np.random.seed(101)
    date_range = pd.date_range(start='2026-01-01', end='2026-08-01', freq='D')
    
    records = []
    segments = ['Enterprise', 'Mid-Market', 'SMB', 'Startup']
    
    for i in range(1000):
        t_date = np.random.choice(date_range)
        t_segment = np.random.choice(segments, p=[0.25, 0.30, 0.25, 0.20])
        
        # Segment-specific revenue generation to make AOV filtering trigger alerts
        if t_segment == 'Enterprise':
            t_rev = round(float(np.random.normal(1200, 200)), 2)
            t_churn = 1 if np.random.random() < 0.085 else 0  # 8.5% churn (violates 7% threshold)
        elif t_segment == 'Startup':
            t_rev = round(float(np.random.normal(450, 80)), 2)  # AOV ~$450 (violates $600 threshold)
            t_churn = 1 if np.random.random() < 0.035 else 0  # 3.5% churn
        else:
            t_rev = round(float(np.random.normal(750, 150)), 2)
            t_churn = 1 if np.random.random() < 0.055 else 0
            
        t_rev = max(100.0, min(10000.0, t_rev))
        
        records.append({
            'transaction_id': 100000 + i,
            'date': pd.Timestamp(t_date).date(),
            'segment': t_segment,
            'revenue': t_rev,
            'churned': t_churn
        })
        
    df = pd.DataFrame(records)
    # Sort chronologically
    df = df.sort_values(by='date').reset_index(drop=True)
    return df

df = load_transaction_data()

# 3. Sidebar Filter Panel Configuration
st.sidebar.header('🔍 Interactive Filters')

# Reset Button
if st.sidebar.button('🔄 Reset Filters'):
    st.rerun()

st.sidebar.markdown("---")

# Widget 1: Date Range Input
min_date = df['date'].min()
max_date = df['date'].max()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Widget 2: Segments Multi-Select
all_segments = df['segment'].unique().tolist()
selected_segments = st.sidebar.multiselect(
    "Filter by Customer Segments",
    options=all_segments,
    default=all_segments
)

# Widget 3: Revenue Slider
min_val = float(df['revenue'].min())
max_val = float(df['revenue'].max())

min_rev, max_rev = st.sidebar.slider(
    "Transaction Revenue Range ($)",
    min_value=int(min_val),
    max_value=int(max_val),
    value=(int(min_val), int(max_val))
)

# Widget 4: Radio selection for visuals
chart_style = st.sidebar.radio(
    "Visualization View",
    options=["Revenue Trend Over Time", "Revenue Distribution by Segment"]
)

# 4. Wire Widgets - Process Filter Chain
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = df[
        (df['date'] >= start_date) &
        (df['date'] <= end_date) &
        (df['segment'].isin(selected_segments)) &
        (df['revenue'] >= min_rev) &
        (df['revenue'] <= max_rev)
    ]
else:
    filtered_df = df.copy()

# 5. Handle Empty Filter Combinations Gracefully
if len(filtered_df) == 0:
    st.warning("⚠️ No data matches the current filters. Try broadening your selection in the sidebar panel!")
    st.stop()

# 6. ALERT MONITORING LAYER
# Compute metrics on the filtered dataset
churn_rate_val = float(filtered_df['churned'].mean() * 100)
aov_val = float(filtered_df['revenue'].mean())

# Simulate Data Quality Null% based on dates (outage week Jan 15-20, 2026)
outage_dates = filtered_df['date'].apply(lambda d: date(2026, 1, 15) <= d <= date(2026, 1, 20))
null_percentage_val = 8.5 if outage_dates.any() else 2.1

current_metrics = {
    "churn_rate": churn_rate_val,
    "avg_order_value": aov_val,
    "null_percentage": null_percentage_val
}

def check_alerts(metrics_dict, thresholds):
    """Checks computed metrics against thresholds config dictionary."""
    triggered = []
    for key, config in thresholds.items():
        if key not in metrics_dict:
            continue
        value = metrics_dict[key]
        threshold = config["threshold"]
        
        breached = False
        if config["direction"] == "above" and value > threshold:
            breached = True
        elif config["direction"] == "below" and value < threshold:
            breached = True
            
        if breached:
            triggered.append({
                "metric": config["metric"],
                "value": value,
                "threshold": threshold,
                "severity": config["severity"],
                "message": config["message"]
            })
    return triggered

alerts = check_alerts(current_metrics, ALERT_THRESHOLDS)

# Render Visual Alerts at top of the page
if alerts:
    for alert in alerts:
        alert_text = (
            f"ALERT: {alert['metric']} is {alert['value']:.1f} "
            f"(threshold: {alert['threshold']}). {alert['message']}"
        )
        if alert["severity"] == "critical":
            st.error(alert_text)
        else:
            st.warning(alert_text)

# 7. Render Dashboard Components using Filtered Data
st.markdown("### Summary Statistics")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(
        label="Staged Records",
        value=f"{len(filtered_df):,}",
        delta=f"{len(filtered_df) - len(df)} from original"
    )
with col2:
    st.metric(
        label="Gross Revenue ($)",
        value=f"${filtered_df['revenue'].sum():,.2f}"
    )
with col3:
    st.metric(
        label="Average Transaction Amount ($)",
        value=f"${filtered_df['revenue'].mean():,.2f}"
    )

st.markdown("---")

# Render selected Chart Type
st.markdown(f"### Visualizing: {chart_style}")
if chart_style == "Revenue Trend Over Time":
    daily_df = filtered_df.groupby('date')['revenue'].sum().reset_index()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily_df['date'],
        y=daily_df['revenue'],
        mode='lines+markers',
        line=dict(color='#1f77b4', width=2.5),
        name='Daily Revenue'
    ))
    fig.update_layout(
        title='Daily Revenue Trend',
        xaxis_title='Date',
        yaxis_title='Revenue ($)',
        height=400,
        margin=dict(l=40, r=40, t=40, b=40)
    )
    st.plotly_chart(fig, use_container_width=True)
    
else:
    segment_df = filtered_df.groupby('segment')['revenue'].sum().reset_index()
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=segment_df['segment'],
        y=segment_df['revenue'],
        marker_color='#ff7f0e',
        name='Segment Revenue'
    ))
    fig.update_layout(
        title='Revenue Breakdown by Customer Segment',
        xaxis_title='Customer Segment',
        yaxis_title='Revenue ($)',
        height=400,
        margin=dict(l=40, r=40, t=40, b=40)
    )
    st.plotly_chart(fig, use_container_width=True)

# 8. Render Transaction Preview Data Table
st.markdown("### Transaction Data Grid (Top 100 Matches)")
st.dataframe(
    filtered_df.head(100)[['transaction_id', 'date', 'segment', 'revenue', 'churned']],
    use_container_width=True
)
