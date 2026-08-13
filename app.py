import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, date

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
        # Log-normal distribution to simulate real sales amounts
        t_rev = round(float(np.random.lognormal(mean=5.5, sigma=0.8)), 2)
        # Cap range between $100 and $10,000
        t_rev = max(100.0, min(10000.0, t_rev))
        
        records.append({
            'transaction_id': 100000 + i,
            'date': pd.Timestamp(t_date).date(),
            'segment': t_segment,
            'revenue': t_rev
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
# Safely unpack date_range picker (could temporarily contain only 1 date during user selection)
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

# 6. Render Dashboard Components using Filtered Data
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
    # Group by date and sum revenue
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
    # Group by segment and sum revenue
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

# 7. Render Transaction Preview Data Table
st.markdown("### Transaction Data Grid (Top 100 Matches)")
st.dataframe(
    filtered_df.head(100)[['transaction_id', 'date', 'segment', 'revenue']],
    use_container_width=True
)
