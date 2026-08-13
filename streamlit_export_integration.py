import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from datetime import datetime
from export_functions import export_analysis, run_weekly_analysis

# Page config
st.set_page_config(layout='wide', page_title='Sales & Churn Analysis Dashboard')

st.title('📊 Sales & Churn Analytics Dashboard')
st.markdown("This dashboard presents business performance indicators and provides automated export features for stakeholders.")

# 1. Load mock analysis data
df, summary_text, charts_dict = run_weekly_analysis()

# Display KPIs in columns
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Total Revenue", value=f"${df['revenue'].sum():,.2f}", delta="+12.5%")
with col2:
    st.metric(label="Active Customers", value=f"{df['active_users'].iloc[-1]:,}", delta="+5.2%")
with col3:
    st.metric(label="Average Churn Rate", value=f"{df['churn_rate'].mean():.2f}%", delta="-0.8%")

st.markdown("---")

# Render interactive Plotly charts side-by-side
chart_cols = st.columns(2)
with chart_cols[0]:
    st.plotly_chart(charts_dict['Revenue Trend'], use_container_width=True)
with chart_cols[1]:
    st.plotly_chart(charts_dict['Churn Rate Trend'], use_container_width=True)

# 2. Add Export Section to Sidebar
st.sidebar.header('📥 Report Export Panel')
st.sidebar.write("Generate and download offline-friendly datasets and summaries.")

if st.sidebar.button('Run Export Pipeline'):
    # Run the export function
    report_dir = export_analysis(df, summary_text, charts_dict, 'output')
    st.sidebar.success(f"✓ Staged in folder: {report_dir}")
    
    # 1. Prepare CSV download button
    csv_data = df.to_csv(index=False).encode('utf-8')
    st.sidebar.download_button(
        label='📊 Download Data (CSV)',
        data=csv_data,
        file_name='churn_analysis_data.csv',
        mime='text/csv',
        key='download_csv'
    )
    
    # 2. Prepare HTML download button
    html_path = f"{report_dir}/interactive_report.html"
    if os.path.exists(html_path):
        with open(html_path, 'r', encoding='utf-8') as f:
            html_data = f.read()
        st.sidebar.download_button(
            label='🌐 Download Report (HTML)',
            data=html_data,
            file_name='interactive_churn_report.html',
            mime='text/html',
            key='download_html'
        )
        
    # 3. Inform about PDF availability
    pdf_path = f"{report_dir}/summary_report.pdf"
    if os.path.exists(pdf_path):
        with open(pdf_path, 'rb') as f:
            pdf_data = f.read()
        st.sidebar.download_button(
            label='📄 Download Summary (PDF)',
            data=pdf_data,
            file_name='executive_summary_report.pdf',
            mime='application/pdf',
            key='download_pdf'
        )
st.sidebar.markdown("---")
st.sidebar.write("Note: Scheduled daily runs occur automatically at **17:00**.")
