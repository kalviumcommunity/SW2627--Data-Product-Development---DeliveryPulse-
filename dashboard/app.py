"""
DeliveryPulse - Enterprise SLA Analytics Platform
Professional dashboard for delivery performance monitoring and analysis
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from pathlib import Path
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="DeliveryPulse | SLA Analytics Platform",
    page_icon="�",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS Styling
st.markdown("""
<style>
    /* Main Content Area */
    .main {
        background-color: #f8f9fa;
    }
    
    /* Metric Cards */
    .metric-container {
        background: white;
        border-radius: 8px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
        border-left: 4px solid #3b82f6;
        height: 100%;
    }
    
    .metric-label {
        font-size: 0.875rem;
        color: #6b7280;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 0.5rem;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #1f2937;
        line-height: 1;
    }
    
    .metric-delta {
        font-size: 0.875rem;
        margin-top: 0.5rem;
    }
    
    /* Alert Styling */
    .alert-critical {
        background-color: #fef2f2;
        border-left: 4px solid #ef4444;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        border-radius: 6px;
    }
    
    .alert-warning {
        background-color: #fffbeb;
        border-left: 4px solid #f59e0b;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        border-radius: 6px;
    }
    
    .alert-info {
        background-color: #eff6ff;
        border-left: 4px solid #3b82f6;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        border-radius: 6px;
    }
    
    # Sidebar Styling - Extraordinary Design
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 50%, #334155 100%);
    }
    
    section[data-testid="stSidebar"] > div {
        background-color: transparent;
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        color: white;
    }
    
    section[data-testid="stSidebar"] label {
        color: rgba(255, 255, 255, 0.9) !important;
        font-weight: 600;
    }
    
    section[data-testid="stSidebar"] .stSelectbox > div > div {
        background-color: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: white;
    }
    
    section[data-testid="stSidebar"] .stRadio > div {
        background-color: rgba(255, 255, 255, 0.05);
        padding: 0.75rem;
        border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    section[data-testid="stSidebar"] .stRadio label {
        color: rgba(255, 255, 255, 0.8) !important;
    }
    
    /* Sidebar Section Headers */
    .sidebar-section {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.3) 0%, rgba(99, 102, 241, 0.3) 100%);
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin: 1rem 0 0.5rem 0;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
    }
    
    .sidebar-section strong {
        color: white;
        font-size: 0.95rem;
        font-weight: 700;
        letter-spacing: 0.5px;
    }
    
    /* Stats Box */
    .stats-box {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(139, 92, 246, 0.2) 100%);
        padding: 1rem;
        border-radius: 12px;
        margin-top: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.15);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    .stats-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.5rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .stats-row:last-child {
        border-bottom: none;
    }
    
    .stats-label {
        color: rgba(255, 255, 255, 0.7);
        font-size: 0.875rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .stats-value {
        color: white;
        font-weight: 700;
        font-size: 1.1rem;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background-color: white;
        padding: 0.5rem;
        border-radius: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 0 1.5rem;
        background-color: transparent;
        border-radius: 6px;
        color: #6b7280;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #3b82f6;
        color: white;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1f2937;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e5e7eb;
    }
    
    /* Data Quality Badge */
    .quality-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .quality-excellent {
        background-color: #d1fae5;
        color: #065f46;
    }
    
    .quality-good {
        background-color: #dbeafe;
        color: #1e40af;
    }
    
    .quality-warning {
        background-color: #fef3c7;
        color: #92400e;
    }
    
    .quality-critical {
        background-color: #fee2e2;
        color: #991b1b;
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    """Load the delivery dataset"""
    base_dir = Path(__file__).resolve().parents[1]
    data_path = base_dir / "data" / "raw" / "deliverypulse_raw.csv"
    
    df = pd.read_csv(data_path)
    
    # Convert datetime columns
    df['order_datetime'] = pd.to_datetime(df['order_datetime'])
    df['pickup_time'] = pd.to_datetime(df['pickup_time'])
    df['delivered_time'] = pd.to_datetime(df['delivered_time'])
    
    # Extract time features
    df['hour'] = df['order_datetime'].dt.hour
    df['day_of_week'] = df['order_datetime'].dt.day_name()
    df['date'] = df['order_datetime'].dt.date
    
    return df

# Load the data
try:
    df = load_data()
    data_loaded = True
except Exception as e:
    st.error(f"Error loading data: {e}")
    data_loaded = False
    df = pd.DataFrame()

if data_loaded:
    # Professional Header with Navigation
    st.markdown("""
    <div style="background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%); padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <div>
                <h1 style="color: white; margin: 0; font-size: 2.5rem; font-weight: 700;">DeliveryPulse</h1>
                <p style="color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0; font-size: 1.1rem;">Real-Time SLA Performance Analytics</p>
            </div>
            <div style="text-align: right;">
                <div style="color: rgba(255,255,255,0.7); font-size: 0.875rem; font-weight: 600; margin-bottom: 0.25rem;">LAST UPDATED</div>
                <div style="color: white; font-size: 1.25rem; font-weight: 600;">{}</div>
            </div>
        </div>
        <div style="border-top: 1px solid rgba(255,255,255,0.2); padding-top: 1rem; display: flex; gap: 2rem; flex-wrap: wrap;">
            <a href="#sla-performance" style="color: white; text-decoration: none; font-weight: 500; padding: 0.5rem 1rem; border-radius: 6px; background: rgba(255,255,255,0.1); transition: all 0.3s;">
                SLA Performance
            </a>
            <a href="#peak-hours" style="color: white; text-decoration: none; font-weight: 500; padding: 0.5rem 1rem; border-radius: 6px; background: rgba(255,255,255,0.1); transition: all 0.3s;">
                Peak Hour Patterns
            </a>
            <a href="#geographic" style="color: white; text-decoration: none; font-weight: 500; padding: 0.5rem 1rem; border-radius: 6px; background: rgba(255,255,255,0.1); transition: all 0.3s;">
                Geographic Performance
            </a>
            <a href="#riders" style="color: white; text-decoration: none; font-weight: 500; padding: 0.5rem 1rem; border-radius: 6px; background: rgba(255,255,255,0.1); transition: all 0.3s;">
                Rider Analytics
            </a>
            <a href="#customer" style="color: white; text-decoration: none; font-weight: 500; padding: 0.5rem 1rem; border-radius: 6px; background: rgba(255,255,255,0.1); transition: all 0.3s;">
                Customer Impact
            </a>
        </div>
    </div>
    """.format(datetime.now().strftime("%B %d, %Y")), unsafe_allow_html=True)
    
    # Extraordinary Sidebar Design
    with st.sidebar:
        # Sidebar Header
        st.markdown("""
        <div style="text-align: center; padding: 2rem 1rem 1.5rem 1rem; border-bottom: 2px solid rgba(59, 130, 246, 0.5);">
            <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700; letter-spacing: 1px;">ANALYTICS CONTROLS</h2>
            <p style="color: rgba(255,255,255,0.6); margin: 0.5rem 0 0 0; font-size: 0.875rem;">Configure Data Filters & View Settings</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Time Period Section
        st.markdown('<div class="sidebar-section"><strong>TIME PERIOD</strong></div>', unsafe_allow_html=True)
        min_date = df['date'].min()
        max_date = df['date'].max()
        date_range = st.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            label_visibility="collapsed"
        )
        
        # Geographic Section
        st.markdown('<div class="sidebar-section"><strong>GEOGRAPHIC FILTERS</strong></div>', unsafe_allow_html=True)
        zones = ['All Zones'] + sorted(df['zone'].unique().tolist())
        selected_zone = st.selectbox("Delivery Zone", zones, label_visibility="collapsed")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        regions = ['All Regions'] + sorted(df['rider_region'].unique().tolist())
        selected_region = st.selectbox("Rider Region", regions, label_visibility="collapsed")
        
        # Time Classification Section
        st.markdown('<div class="sidebar-section"><strong>TIME CLASSIFICATION</strong></div>', unsafe_allow_html=True)
        peak_filter = st.radio(
            "Peak Hours",
            ['All Hours', 'Peak Only', 'Non-Peak'],
            label_visibility="collapsed"
        )
        
        # SLA Status Section
        st.markdown('<div class="sidebar-section"><strong>SLA STATUS FILTER</strong></div>', unsafe_allow_html=True)
        sla_filter = st.radio(
            "Status",
            ['All Orders', 'Violations', 'Compliant'],
            label_visibility="collapsed"
        )
        
        # Quick Stats with Better Design
        st.markdown('<div class="sidebar-section"><strong>DATASET SUMMARY</strong></div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="stats-box">
            <div class="stats-row">
                <span class="stats-label">Total Records</span>
                <span class="stats-value">{len(df):,}</span>
            </div>
            <div class="stats-row">
                <span class="stats-label">Delivery Zones</span>
                <span class="stats-value">{df['zone'].nunique()}</span>
            </div>
            <div class="stats-row">
                <span class="stats-label">Active Riders</span>
                <span class="stats-value">{df['rider_name'].nunique()}</span>
            </div>
            <div class="stats-row">
                <span class="stats-label">Partner Restaurants</span>
                <span class="stats-value">{df['restaurant_name'].nunique()}</span>
            </div>
            <div class="stats-row">
                <span class="stats-label">Date Range</span>
                <span class="stats-value" style="font-size: 0.85rem;">{min_date.strftime('%m/%d')} - {max_date.strftime('%m/%d')}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Footer
        st.markdown("""
        <div style="margin-top: 2rem; padding-top: 1rem; border-top: 1px solid rgba(255,255,255,0.1); text-align: center;">
            <div style="color: rgba(255,255,255,0.5); font-size: 0.75rem;">DeliveryPulse Analytics v2.0</div>
            <div style="color: rgba(255,255,255,0.4); font-size: 0.7rem; margin-top: 0.25rem;">© 2026 All Rights Reserved</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Apply filters
    filtered_df = df.copy()
    
    if len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['date'] >= date_range[0]) & 
            (filtered_df['date'] <= date_range[1])
        ]
    
    if selected_zone != 'All Zones':
        filtered_df = filtered_df[filtered_df['zone'] == selected_zone]
    
    if selected_region != 'All Regions':
        filtered_df = filtered_df[filtered_df['rider_region'] == selected_region]
    
    if peak_filter == 'Peak Only':
        filtered_df = filtered_df[filtered_df['peak_hour_flag'] == 'yes']
    elif peak_filter == 'Non-Peak':
        filtered_df = filtered_df[filtered_df['peak_hour_flag'] == 'no']
    
    if sla_filter == 'Violations':
        filtered_df = filtered_df[filtered_df['sla_violation'] == 1]
    elif sla_filter == 'Compliant':
        filtered_df = filtered_df[filtered_df['sla_violation'] == 0]
    
    # Key Performance Indicators
    st.markdown('<div class="section-header">Executive Summary</div>', unsafe_allow_html=True)
    
    total_orders = len(filtered_df)
    sla_violations = filtered_df['sla_violation'].sum()
    sla_compliance = ((total_orders - sla_violations) / total_orders * 100) if total_orders > 0 else 0
    avg_delivery_time = filtered_df['delivery_minutes'].mean()
    total_refunds = filtered_df['refund_amount'].sum()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">Total Orders</div>
            <div class="metric-value">{total_orders:,}</div>
            <div class="metric-delta" style="color: #6b7280;">Filtered Period</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">SLA Compliance</div>
            <div class="metric-value" style="color: {'#10b981' if sla_compliance >= 95 else '#ef4444'};">{sla_compliance:.1f}%</div>
            <div class="metric-delta">Target: 95%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">SLA Violations</div>
            <div class="metric-value" style="color: #ef4444;">{sla_violations:,}</div>
            <div class="metric-delta">{(sla_violations/total_orders*100):.1f}% of orders</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">Avg Delivery Time</div>
            <div class="metric-value">{avg_delivery_time:.1f} min</div>
            <div class="metric-delta">Target: 25 min</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">Total Refunds</div>
            <div class="metric-value">${total_refunds:,.0f}</div>
            <div class="metric-delta">{filtered_df[filtered_df['refund_amount']>0].shape[0]} orders</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Critical Alert System
    peak_violations = filtered_df[filtered_df['peak_hour_flag'] == 'yes']['sla_violation'].sum()
    peak_orders = len(filtered_df[filtered_df['peak_hour_flag'] == 'yes'])
    peak_violation_rate = (peak_violations / peak_orders * 100) if peak_orders > 0 else 0
    
    if peak_violation_rate > 15:
        st.markdown(f"""
        <div class="alert-critical">
            <strong>CRITICAL ALERT:</strong> Peak hour SLA violation rate is {peak_violation_rate:.1f}% 
            ({peak_violations:,} violations out of {peak_orders:,} peak hour orders). Immediate action required.
        </div>
        """, unsafe_allow_html=True)
    elif peak_violation_rate > 10:
        st.markdown(f"""
        <div class="alert-warning">
            <strong>WARNING:</strong> Peak hour SLA violation rate is {peak_violation_rate:.1f}% 
            ({peak_violations:,} violations out of {peak_orders:,} peak hour orders). Monitor closely.
        </div>
        """, unsafe_allow_html=True)
    elif sla_compliance >= 95:
        st.markdown(f"""
        <div class="alert-info">
            <strong>STATUS:</strong> Performance is within target. SLA compliance at {sla_compliance:.1f}%. 
            Peak hour violation rate: {peak_violation_rate:.1f}%.
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Main Analysis Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "SLA Performance Analysis", 
        "Peak Hour Patterns",
        "Geographic Performance",
        "Rider Analytics",
        "Customer Impact"
    ])
    
    with tab1:
        st.markdown('<a name="sla-performance"></a>', unsafe_allow_html=True)
        st.markdown('<div class="section-header">SLA Performance & Root Cause Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # SLA violations over time
            daily_violations = filtered_df.groupby('date').agg({
                'sla_violation': ['sum', 'count']
            }).reset_index()
            daily_violations.columns = ['date', 'violations', 'total_orders']
            daily_violations['violation_rate'] = (daily_violations['violations'] / daily_violations['total_orders'] * 100)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily_violations['date'],
                y=daily_violations['violation_rate'],
                mode='lines+markers',
                name='Violation Rate (%)',
                line=dict(color='#ef4444', width=3),
                marker=dict(size=6),
                fill='tozeroy',
                fillcolor='rgba(239, 68, 68, 0.1)'
            ))
            fig.update_layout(
                title="Daily SLA Violation Rate Trend",
                xaxis_title="Date",
                yaxis_title="Violation Rate (%)",
                hovermode='x unified',
                template="plotly_white",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Violations by peak vs non-peak
            peak_analysis = filtered_df.groupby('peak_hour_flag').agg({
                'sla_violation': ['sum', 'count']
            }).reset_index()
            peak_analysis.columns = ['peak_hour', 'violations', 'total']
            peak_analysis['violation_rate'] = peak_analysis['violations'] / peak_analysis['total'] * 100
            
            fig = px.bar(
                peak_analysis,
                x='peak_hour',
                y='violation_rate',
                color='peak_hour',
                title="SLA Violation Rate: Peak vs Non-Peak Hours",
                labels={'peak_hour': 'Period', 'violation_rate': 'Violation Rate (%)'},
                text='violation_rate',
                color_discrete_map={'yes': '#ef4444', 'no': '#10b981'},
                template="plotly_white",
                height=400
            )
            fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
        
        # Delay analysis
        st.markdown('<div class="section-header">Root Cause Analysis: Delay Factors</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            avg_rider_delay = filtered_df[filtered_df['sla_violation'] == 1]['rider_delay_minutes'].mean()
            st.metric("Avg Rider Delay (Violations)", f"{avg_rider_delay:.1f} min")
        
        with col2:
            avg_restaurant_delay = filtered_df[filtered_df['sla_violation'] == 1]['restaurant_delay_minutes'].mean()
            st.metric("Avg Restaurant Delay (Violations)", f"{avg_restaurant_delay:.1f} min")
        
        with col3:
            avg_distance_violation = filtered_df[filtered_df['sla_violation'] == 1]['distance_km'].mean()
            st.metric("Avg Distance (Violations)", f"{avg_distance_violation:.1f} km")
        
        # Delay comparison
        col1, col2 = st.columns(2)
        
        with col1:
            delay_comparison = filtered_df.groupby('sla_violation').agg({
                'rider_delay_minutes': 'mean',
                'restaurant_delay_minutes': 'mean'
            }).reset_index()
            delay_comparison['sla_violation'] = delay_comparison['sla_violation'].map({0: 'No Violation', 1: 'Violation'})
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=delay_comparison['sla_violation'],
                y=delay_comparison['rider_delay_minutes'],
                name='Rider Delay',
                marker_color='indianred'
            ))
            fig.add_trace(go.Bar(
                x=delay_comparison['sla_violation'],
                y=delay_comparison['restaurant_delay_minutes'],
                name='Restaurant Delay',
                marker_color='lightsalmon'
            ))
            fig.update_layout(
                title="Average Delays: Violation vs No Violation",
                xaxis_title="SLA Status",
                yaxis_title="Delay (minutes)",
                barmode='group',
                template="plotly_white",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Distance vs delivery time scatter
            fig = px.scatter(
                filtered_df,
                x='distance_km',
                y='delivery_minutes',
                color='sla_violation',
                title="Distance vs Delivery Time Analysis",
                labels={'distance_km': 'Distance (km)', 'delivery_minutes': 'Delivery Time (min)'},
                color_discrete_map={0: '#10b981', 1: '#ef4444'},
                trendline="ols",
                template="plotly_white",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.markdown('<a name="peak-hours"></a>', unsafe_allow_html=True)
        st.markdown('<div class="section-header">Peak Hour Performance Patterns</div>', unsafe_allow_html=True)
        
        # Hourly analysis
        col1, col2 = st.columns(2)
        
        with col1:
            hourly_violations = filtered_df.groupby('hour').agg({
                'sla_violation': ['sum', 'count']
            }).reset_index()
            hourly_violations.columns = ['hour', 'violations', 'total']
            hourly_violations['violation_rate'] = hourly_violations['violations'] / hourly_violations['total'] * 100
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=hourly_violations['hour'],
                y=hourly_violations['total'],
                name='Total Orders',
                marker_color='lightblue',
                yaxis='y'
            ))
            fig.add_trace(go.Scatter(
                x=hourly_violations['hour'],
                y=hourly_violations['violation_rate'],
                name='Violation Rate (%)',
                marker_color='red',
                mode='lines+markers',
                yaxis='y2'
            ))
            fig.update_layout(
                title="Hourly Order Volume & SLA Violations",
                xaxis_title="Hour of Day",
                yaxis=dict(title="Total Orders"),
                yaxis2=dict(title="Violation Rate (%)", overlaying='y', side='right'),
                hovermode='x unified',
                template="plotly_white",
                height=450
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Peak hour identification
            peak_hours = hourly_violations.nlargest(5, 'total')
            
            fig = px.bar(
                peak_hours,
                x='hour',
                y='violations',
                title="Top 5 Peak Hours by Violations",
                labels={'hour': 'Hour of Day', 'violations': 'Total Violations'},
                text='violations',
                color='violation_rate',
                color_continuous_scale='Reds',
                template="plotly_white",
                height=450
            )
            fig.update_traces(textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
        
        # Day of week analysis
        st.markdown('<div class="section-header">Weekly Performance Patterns</div>', unsafe_allow_html=True)
        
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_violations = filtered_df.groupby('day_of_week').agg({
            'sla_violation': ['sum', 'count']
        }).reset_index()
        dow_violations.columns = ['day', 'violations', 'total']
        dow_violations['violation_rate'] = dow_violations['violations'] / dow_violations['total'] * 100
        dow_violations['day'] = pd.Categorical(dow_violations['day'], categories=day_order, ordered=True)
        dow_violations = dow_violations.sort_values('day')
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=dow_violations['day'],
            y=dow_violations['total'],
            name='Total Orders',
            marker_color='lightblue'
        ))
        fig.add_trace(go.Scatter(
            x=dow_violations['day'],
            y=dow_violations['violation_rate'],
            name='Violation Rate (%)',
            marker_color='red',
            mode='lines+markers',
            yaxis='y2'
        ))
        fig.update_layout(
            title="Weekly Pattern: Orders & Violations",
            xaxis_title="Day of Week",
            yaxis=dict(title="Total Orders"),
            yaxis2=dict(title="Violation Rate (%)", overlaying='y', side='right'),
            template="plotly_white",
            height=450
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Peak hour heatmap
        st.markdown('<div class="section-header">Violation Heatmap: Hour × Day of Week</div>', unsafe_allow_html=True)
        
        heatmap_data = filtered_df.pivot_table(
            index='hour',
            columns='day_of_week',
            values='sla_violation',
            aggfunc='mean'
        ) * 100
        heatmap_data = heatmap_data[day_order]
        
        fig = px.imshow(
            heatmap_data,
            labels=dict(x="Day of Week", y="Hour of Day", color="Violation Rate (%)"),
            title="SLA Violation Rate Heatmap",
            color_continuous_scale="Reds",
            aspect="auto",
            template="plotly_white",
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.markdown('<a name="geographic"></a>', unsafe_allow_html=True)
        st.markdown('<div class="section-header">Geographic Performance Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Zone analysis
            zone_analysis = filtered_df.groupby('zone').agg({
                'sla_violation': ['sum', 'count'],
                'delivery_minutes': 'mean',
                'distance_km': 'mean'
            }).reset_index()
            zone_analysis.columns = ['zone', 'violations', 'total', 'avg_delivery_time', 'avg_distance']
            zone_analysis['violation_rate'] = zone_analysis['violations'] / zone_analysis['total'] * 100
            
            fig = px.bar(
                zone_analysis,
                x='zone',
                y='violation_rate',
                color='violation_rate',
                title="SLA Violation Rate by Zone",
                labels={'zone': 'Zone', 'violation_rate': 'Violation Rate (%)'},
                text='violation_rate',
                color_continuous_scale='Reds',
                template="plotly_white",
                height=450
            )
            fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Region analysis
            region_analysis = filtered_df.groupby('rider_region').agg({
                'sla_violation': ['sum', 'count']
            }).reset_index()
            region_analysis.columns = ['region', 'violations', 'total']
            region_analysis['violation_rate'] = region_analysis['violations'] / region_analysis['total'] * 100
            
            fig = px.pie(
                region_analysis,
                values='total',
                names='region',
                title="Order Distribution by Rider Region",
                hole=0.4,
                template="plotly_white",
                height=450
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Zone metrics table
        st.markdown('<div class="section-header">Detailed Zone Performance Metrics</div>', unsafe_allow_html=True)
        
        zone_metrics = filtered_df.groupby('zone').agg({
            'order_id': 'count',
            'sla_violation': 'sum',
            'delivery_minutes': 'mean',
            'distance_km': 'mean',
            'rider_delay_minutes': 'mean',
            'restaurant_delay_minutes': 'mean',
            'refund_amount': 'sum'
        }).reset_index()
        
        zone_metrics.columns = ['Zone', 'Total Orders', 'Violations', 'Avg Delivery (min)', 
                               'Avg Distance (km)', 'Avg Rider Delay', 'Avg Restaurant Delay', 'Total Refunds']
        zone_metrics['Violation Rate (%)'] = (zone_metrics['Violations'] / zone_metrics['Total Orders'] * 100).round(2)
        
        # Sort by violation rate
        zone_metrics = zone_metrics.sort_values('Violation Rate (%)', ascending=False)
        
        st.dataframe(zone_metrics.style.background_gradient(subset=['Violation Rate (%)'], cmap='Reds'), 
                    use_container_width=True)
    
    with tab4:
        st.markdown('<a name="riders"></a>', unsafe_allow_html=True)
        st.markdown('<div class="section-header">Rider Performance Analytics</div>', unsafe_allow_html=True)
        
        # Top riders by violations
        col1, col2 = st.columns(2)
        
        with col1:
            rider_performance = filtered_df.groupby('rider_name').agg({
                'order_id': 'count',
                'sla_violation': 'sum',
                'rider_delay_minutes': 'mean',
                'delivery_minutes': 'mean'
            }).reset_index()
            rider_performance.columns = ['Rider', 'Total Deliveries', 'Violations', 'Avg Delay', 'Avg Delivery Time']
            rider_performance['Violation Rate (%)'] = (rider_performance['Violations'] / rider_performance['Total Deliveries'] * 100).round(2)
            
            # Top 10 riders by violations
            top_violators = rider_performance.nlargest(10, 'Violations')
            
            fig = px.bar(
                top_violators,
                x='Rider',
                y='Violations',
                color='Violation Rate (%)',
                title="Top 10 Riders by SLA Violations",
                text='Violations',
                color_continuous_scale='Reds',
                template="plotly_white",
                height=450
            )
            fig.update_traces(textposition='outside')
            fig.update_xaxes(tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Rider delay distribution
            fig = px.box(
                filtered_df,
                x='sla_violation',
                y='rider_delay_minutes',
                color='sla_violation',
                title="Rider Delay Distribution: Violation vs No Violation",
                labels={'sla_violation': 'SLA Status', 'rider_delay_minutes': 'Rider Delay (min)'},
                color_discrete_map={0: '#10b981', 1: '#ef4444'},
                template="plotly_white",
                height=450
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Rider performance table
        st.markdown('<div class="section-header">Detailed Rider Performance Report</div>', unsafe_allow_html=True)
        
        rider_table = rider_performance.sort_values('Violation Rate (%)', ascending=False).head(20)
        st.dataframe(rider_table.style.background_gradient(subset=['Violation Rate (%)'], cmap='Reds'),
                    use_container_width=True)
    
    with tab5:
        st.markdown('<a name="customer"></a>', unsafe_allow_html=True)
        st.markdown('<div class="section-header">Customer Impact Analysis</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        total_complaints = filtered_df[filtered_df['customer_complaint'] == 'yes'].shape[0]
        complaint_rate = (total_complaints / len(filtered_df) * 100) if len(filtered_df) > 0 else 0
        
        with col1:
            st.metric("Total Complaints", f"{total_complaints:,}")
        
        with col2:
            st.metric("Complaint Rate", f"{complaint_rate:.2f}%")
        
        with col3:
            refund_with_violation = filtered_df[filtered_df['sla_violation'] == 1]['refund_amount'].sum()
            st.metric("Refunds from Violations", f"${refund_with_violation:,.2f}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Complaint reasons
            complaints_df = filtered_df[filtered_df['customer_complaint'] == 'yes']
            if len(complaints_df) > 0:
                complaint_reasons = complaints_df['complaint_reason'].value_counts().reset_index()
                complaint_reasons.columns = ['Reason', 'Count']
                
                fig = px.bar(
                    complaint_reasons.head(10),
                    x='Count',
                    y='Reason',
                    orientation='h',
                    title="Top Complaint Reasons",
                    text='Count',
                    template="plotly_white",
                    height=450
                )
                fig.update_traces(textposition='outside')
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Refund reasons
            refunds_df = filtered_df[filtered_df['refund_amount'] > 0]
            if len(refunds_df) > 0:
                refund_reasons = refunds_df.groupby('refund_reason')['refund_amount'].sum().reset_index()
                refund_reasons.columns = ['Reason', 'Total Amount']
                refund_reasons = refund_reasons.sort_values('Total Amount', ascending=False).head(10)
                
                fig = px.pie(
                    refund_reasons,
                    values='Total Amount',
                    names='Reason',
                    title="Refund Amount by Reason",
                    hole=0.4,
                    template="plotly_white",
                    height=450
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Complaints vs violations
        st.markdown('<div class="section-header">Complaint & SLA Violation Correlation</div>', unsafe_allow_html=True)
        
        complaint_violation = filtered_df.groupby(['customer_complaint', 'sla_violation']).size().reset_index(name='count')
        complaint_violation['customer_complaint'] = complaint_violation['customer_complaint'].map({'yes': 'Complaint', 'no': 'No Complaint'})
        complaint_violation['sla_violation'] = complaint_violation['sla_violation'].map({1: 'Violation', 0: 'No Violation'})
        
        fig = px.bar(
            complaint_violation,
            x='customer_complaint',
            y='count',
            color='sla_violation',
            title="Complaints vs SLA Violations",
            barmode='group',
            text='count',
            template="plotly_white",
            height=450
        )
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)
    
    # Footer - Concise Insights
    st.markdown("---")
    st.markdown('<div class="section-header">Executive Summary</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Key Findings**
        - Peak hours show {:.1f}% higher violation rates
        - Zone performance varies by {:.1f} percentage points
        - Rider delays average {:.1f} min during violations
        """.format(
            peak_violation_rate - (filtered_df[filtered_df['peak_hour_flag']=='no']['sla_violation'].mean()*100) if len(filtered_df[filtered_df['peak_hour_flag']=='no']) > 0 else 0,
            filtered_df.groupby('zone')['sla_violation'].mean().max()*100 - filtered_df.groupby('zone')['sla_violation'].mean().min()*100,
            filtered_df[filtered_df['sla_violation']==1]['rider_delay_minutes'].mean()
        ))
    
    with col2:
        st.markdown("""
        **Immediate Actions**
        - Allocate more riders during 6-8 PM
        - Target high-violation zones for improvement
        - Implement rider performance training
        """)
    
    with col3:
        st.markdown("""
        **Strategic Goals**
        - Achieve 95%+ SLA compliance
        - Reduce peak hour violations by 50%
        - Improve customer satisfaction scores
        """)

else:
    st.error("Unable to load data. Please ensure the dataset exists at: data/raw/deliverypulse_raw.csv")
