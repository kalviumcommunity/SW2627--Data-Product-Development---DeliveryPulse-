import os
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Ensure output directory exists
os.makedirs('output', exist_ok=True)

# Generate synthetic transaction dataset
def load_synthetic_data():
    np.random.seed(42)
    n_rows = 500
    
    segments = ['Enterprise', 'Mid-Market', 'SMB', 'Starter']
    segment_weights = [0.15, 0.25, 0.40, 0.20]
    
    # Generate random activity dates over the last 90 days
    start_date = pd.to_datetime('2024-01-01')
    end_date = pd.to_datetime('2024-12-31')
    dates = pd.date_range(start_date, end_date, freq='D')
    
    data = {
        'customer_id': [f"CUST_{i+10001}" for i in range(n_rows)],
        'segment': np.random.choice(segments, size=n_rows, p=segment_weights),
        'revenue': [round(float(np.random.exponential(1500) + 50), 2) for _ in range(n_rows)],
        'last_activity': np.random.choice(dates, size=n_rows),
        'churn_risk': np.random.choice(['Low', 'Medium', 'High'], size=n_rows, p=[0.7, 0.2, 0.1])
    }
    df = pd.DataFrame(data)
    df['last_activity'] = pd.to_datetime(df['last_activity']).dt.date
    return df, start_date.date(), end_date.date()

# ----------------- CHART GENERATION FUNCTIONS -----------------

def generate_revenue_trend():
    months = pd.date_range('2024-01-01', periods=12, freq='ME') # ME represents month end
    revenue = [4.2, 4.5, 4.8, 4.6, 5.0, 5.1, 4.9, 4.7, 5.2, 5.4, 5.5, 5.2]
    
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(months, revenue, marker='o', linewidth=2, color='#1f77b4')
    ax.set_title('Monthly Revenue Trend (2024)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Month', fontsize=12)
    ax.set_ylabel('Revenue ($M)', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    # Add target line
    ax.axhline(y=5.0, color='#2ca02c', linestyle='--', linewidth=1.5, label='Target: $5M')
    ax.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig('output/revenue_trend.png', dpi=300)
    return fig

def generate_customer_trends():
    months = pd.date_range('2024-01-01', periods=12, freq='ME')
    active_customers = [2000, 2050, 2100, 2150, 2200, 2250, 2300, 2350, 2400, 2420, 2450, 2500]
    churned_customers = [120, 115, 110, 105, 98, 90, 85, 80, 75, 70, 68, 65]
    
    fig, ax1 = plt.subplots(figsize=(12, 5))
    
    color = '#1f77b4' # Primary blue
    ax1.set_xlabel('Month', fontsize=12)
    ax1.set_ylabel('Active Customers', color=color, fontsize=12)
    ax1.plot(months, active_customers, color=color, marker='o', linewidth=2, label='Active Customers')
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.grid(True, alpha=0.3)
    
    ax2 = ax1.twinx()
    color = '#ff7f0e' # Secondary orange
    ax2.set_ylabel('Churned Customers', color=color, fontsize=12)
    ax2.plot(months, churned_customers, color=color, marker='x', linewidth=2, linestyle='--', label='Churned Customers')
    ax2.tick_params(axis='y', labelcolor=color)
    
    # Combine legends
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    
    plt.title('Monthly Active vs Churned Customers (2024)', fontsize=14, fontweight='bold', pad=15)
    plt.tight_layout()
    plt.savefig('output/customer_trends.png', dpi=300)
    return fig

def generate_aov_trend():
    months = pd.date_range('2024-01-01', periods=12, freq='ME')
    aov = [135, 137, 136, 138, 140, 142, 141, 143, 145, 144, 146, 145]
    
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(months, aov, marker='s', linewidth=2, color='#2ca02c') # Success green
    ax.set_title('Average Order Value (AOV) Monthly Trend (2024)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Month', fontsize=12)
    ax.set_ylabel('AOV ($)', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    # Add average Order Value reference line
    avg_aov = sum(aov) / len(aov)
    ax.axhline(y=avg_aov, color='#d62728', linestyle=':', linewidth=1.5, label=f'Average: ${avg_aov:.1f}')
    ax.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig('output/aov_trend.png', dpi=300)
    return fig

def generate_revenue_by_segment():
    segments = ['Enterprise', 'Mid-Market', 'SMB', 'Starter']
    segment_revenue = [2.1, 1.5, 1.0, 0.6]
    segment_colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(segments, segment_revenue, color=segment_colors)
    ax.set_xlabel('Revenue ($M)', fontsize=12)
    ax.set_title('Revenue by Customer Segment', fontsize=14, fontweight='bold', pad=15)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Add value labels on bars
    for bar, val in zip(bars, segment_revenue):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2,
                f'${val}M', va='center', fontsize=11, fontweight='bold')
                
    plt.tight_layout()
    plt.savefig('output/revenue_by_segment.png', dpi=300)
    return fig

# ----------------- STREAMLIT LAYOUT & APP -----------------

def main():
    st.set_page_config(layout='wide', page_title='Business Performance Dashboard')
    st.title('Business Performance Dashboard')
    
    # Load synthetic dataset and bounds
    df, min_date, max_date = load_synthetic_data()
    
    # LEVEL 1: Status (Top Row - KPI cards)
    st.subheader('Status: Key Performance Indicators')
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(label='Revenue', value='$5.2M', delta='+12.5%')
    with col2:
        st.metric(label='Active Customers', value='2,500', delta='+5.2%')
    with col3:
        st.metric(label='Avg Order Value', value='$145', delta='+3.1%')
    with col4:
        st.metric(label='Churn Rate', value='4.8%', delta='-1.2%', delta_color='inverse')
    with col5:
        st.metric(label='NPS Score', value='72', delta='+4')
        
    st.divider()
    
    # LEVEL 2: Trends (Time Series Section)
    st.subheader('Trends: Trailing 12-Month Performance')
    trend_col1, trend_col2 = st.columns(2)
    
    with trend_col1:
        st.write("**Monthly Revenue Trend**")
        fig_rev = generate_revenue_trend()
        st.pyplot(fig_rev)
        st.caption("Trailing 12-month revenue compared to target line ($5.0M).")
        
    with trend_col2:
        st.write("**Active vs Churned Customers**")
        fig_cust = generate_customer_trends()
        st.pyplot(fig_cust)
        st.caption("Comparison of growth in active users (left axis) against monthly churned counts (right axis).")
        
    # Additional Level 2 chart (Choose your own trend)
    st.write("**Average Order Value (AOV) Trend**")
    fig_aov = generate_aov_trend()
    st.pyplot(fig_aov)
    st.caption("Trailing 12-month average order value compared to trailing annual average ($142.1).")
    
    st.divider()
    
    # LEVEL 3: Segments (Comparison Chart Section)
    st.subheader('Segments: Customer Performance breakdowns')
    seg_col1, seg_col2 = st.columns([2, 1])
    
    with seg_col1:
        fig_seg = generate_revenue_by_segment()
        st.pyplot(fig_seg)
        
    with seg_col2:
        st.write("#### Segment Distribution Analysis")
        st.write("""
        This section answers: *Which parts of the business need attention?*
        
        - **Enterprise** continues to drive the highest gross share with **$2.1M**, representing our core revenue anchor.
        - **Mid-Market** follows with **$1.5M**, showing healthy expansion potential.
        - **SMB** accounts for **$1.0M**, but requires closer monitoring due to higher customer transaction volume.
        - **Starter** generates **$0.6M**, acting as the main funnel entry point.
        """)
        
    st.divider()
    
    # LEVEL 4: Progressive Disclosure (Detail Section)
    st.subheader('Detailed Data Explorer')
    st.write("Zoom in on anomalies and export transaction records for external audits.")
    
    # Sidebar filters for drill-down
    st.sidebar.header('Filters')
    selected_segment = st.sidebar.selectbox('Customer Segment', ['All', 'Enterprise', 'Mid-Market', 'SMB', 'Starter'])
    
    # Date Range Input filter
    date_range = st.sidebar.date_input('Date Range', value=(min_date, max_date), min_value=min_date, max_value=max_date)
    
    # Apply filters dynamically
    filtered_df = df.copy()
    if selected_segment != 'All':
        filtered_df = filtered_df[filtered_df['segment'] == selected_segment]
        
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_d, end_d = date_range
        filtered_df = filtered_df[(filtered_df['last_activity'] >= start_d) & (filtered_df['last_activity'] <= end_d)]
        
    st.write(f'Showing {len(filtered_df):,} records matching the active filters')
    st.dataframe(filtered_df[['customer_id', 'segment', 'revenue', 'last_activity', 'churn_risk']], use_container_width=True)
    
    # Export option
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label='Download CSV',
        data=csv,
        file_name='filtered_data.csv',
        mime='text/csv'
    )

if __name__ == "__main__":
    # Generate all chart image files in the output directory
    generate_revenue_trend()
    generate_customer_trends()
    generate_aov_trend()
    generate_revenue_by_segment()
    
    # Run Streamlit main layout if executed as st app
    main()
