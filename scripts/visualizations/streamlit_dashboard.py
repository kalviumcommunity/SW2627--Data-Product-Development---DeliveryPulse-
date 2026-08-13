"""
Streamlit dashboard embedding the Plotly charts.

Run: `streamlit run scripts/visualizations/streamlit_dashboard.py`
Requires: streamlit, pandas, sqlalchemy, plotly
"""
import os
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.io as pio
from sqlalchemy import create_engine

BASE = Path('output/plots')


def get_engine():
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        st.error('Set DATABASE_URL environment variable')
        st.stop()
    return create_engine(database_url)


st.set_page_config(layout='wide', page_title='Interactive Sales Dashboard')

st.title('Interactive Sales Dashboard')

cols = st.columns([2,1])
with cols[0]:
    st.header('Revenue Trend')
    chart1_path = BASE / 'chart1_revenue_trend.html'
    if chart1_path.exists():
        st.components.v1.html(chart1_path.read_text(encoding='utf-8'), height=520)
    else:
        st.info('Generate charts first: `python scripts/visualizations/plotly_interactives.py`')

with cols[1]:
    st.header('Metric Selector')
    chart3_path = BASE / 'chart3_metric_selector.html'
    if chart3_path.exists():
        st.components.v1.html(chart3_path.read_text(encoding='utf-8'), height=520)
    else:
        st.info('Generate charts first.')

st.markdown('---')
st.header('Product Performance')
chart2_path = BASE / 'chart2_product_performance.html'
if chart2_path.exists():
    st.components.v1.html(chart2_path.read_text(encoding='utf-8'), height=700)
else:
    st.info('Generate charts first.')

st.sidebar.header('Quick Actions')
if st.sidebar.button('Generate charts now'):
    # run generator
    import subprocess, sys
    subprocess.run([sys.executable, 'scripts/visualizations/plotly_interactives.py'])
    st.experimental_rerun()
