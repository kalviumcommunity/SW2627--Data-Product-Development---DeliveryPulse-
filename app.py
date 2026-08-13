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
import streamlit as st
import pandas as pd
import io


def overview():
    st.title("Business Overview")

    # KPI row above the fold
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.metric("Revenue", "$5.2M", "+12.5%")
    with k2:
        st.metric("Active Users", "2,500", "+5.2%")
    with k3:
        st.metric("Average Order Value", "$45", "+2.1%")
    with k4:
        st.metric("Churn Rate", "5.2%", "-2.8%", delta_color="inverse")
    with k5:
        st.metric("Customer Satisfaction", "4.2/5", "+0.3%")

    st.divider()

    st.header("Key Metrics")
    st.subheader("Monthly Summary")
    st.write("KPI cards and key metrics will appear here. Charts and tables will be added in future iterations.")

    with st.expander("About These Metrics"):
        st.write(
            "Revenue = sum of order amounts for current month.\n"
            "Active Users = distinct users with activity this month.\n"
            "Churn = percent of customers not returning within 30 days."
        )


def trends():
    st.title("Trend Analysis")

    st.header("Revenue Trends")
    st.subheader("Monthly Revenue (Last 12 Months)")
    st.write("Chart placeholder")

    st.divider()

    st.header("Customer Metrics")
    st.subheader("Active Customers Over Time")
    st.write("Chart placeholder")

    with st.expander("Data Notes"):
        st.write("Time-series charts will be driven by validated aggregates. Placeholders are shown until data is connected.")


def data_explorer():
    st.title("Data Explorer")

    st.header("Filters")
    st.subheader("Date range and segments")

    left, right = st.columns([1, 3])
    with left:
        st.write("Filter controls")
        st.date_input("Start date")
        st.date_input("End date")
    with right:
        st.write("Upload a CSV or JSON file to preview your dataset")

    uploaded_file = st.file_uploader("Upload your dataset", type=["csv", "json"]) 

    if uploaded_file is None:
        st.info("Upload a CSV or JSON file to begin.")
        return

    # Load file with safe handling
    try:
        if uploaded_file.name.lower().endswith('.csv'):
            # use text IO to support different encodings
            uploaded_bytes = uploaded_file.read()
            df = pd.read_csv(io.BytesIO(uploaded_bytes))
        elif uploaded_file.name.lower().endswith('.json'):
            uploaded_bytes = uploaded_file.read()
            df = pd.read_json(io.BytesIO(uploaded_bytes))
        else:
            st.error("Unsupported file type. Please upload CSV or JSON.")
            return

        if df.shape[0] == 0 or df.shape[1] == 0:
            st.warning("Uploaded file is empty.")
            return

    except Exception:
        st.error("Could not read this file. Check the format and try again.")
        return

    # Persist in session for downstream use
    st.session_state['uploaded_df'] = df

    # Top-level dataset metrics
    st.header("Dataset Preview")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Rows", f"{len(df):,}")
    with col2:
        st.metric("Columns", str(len(df.columns)))
    with col3:
        null_pct = (df.isnull().sum().sum() / (df.shape[0] * df.shape[1]) * 100)
        st.metric("Null %", f"{null_pct:.1f}%")

    st.subheader("First 10 Rows")
    st.dataframe(df.head(10), use_container_width=True)

    st.subheader("Column Summary")
    summary = pd.DataFrame({
        "Column": df.columns,
        "Type": df.dtypes.astype(str).values,
        "Non-Null": df.notnull().sum().values,
        "Null Count": df.isnull().sum().values,
        "Null %": (df.isnull().sum() / len(df) * 100).round(1).values
    })
    st.dataframe(summary, use_container_width=True)

    # Descriptive stats for numeric columns
    st.subheader("Descriptive Statistics")
    try:
        desc = df.describe()
        st.dataframe(desc, use_container_width=True)
    except Exception:
        st.info("No numeric columns available for descriptive statistics.")

    # Quick exploration: simple chart for a selected numeric column
    st.subheader("Quick Exploration")
    numeric_cols = df.select_dtypes(include='number').columns.tolist()
    if numeric_cols:
        selected_col = st.selectbox("Select a column to visualise", numeric_cols, key='quick_col')
        if selected_col:
            st.bar_chart(df[selected_col].value_counts().head(20))
    else:
        st.info("No numeric columns available for quick charts.")

    st.divider()

    with st.expander("Export Options"):
        st.write("CSV export and scheduled export options will be available here.")


def main():
    st.set_page_config(page_title="Analytics Dashboard", layout="wide")

    # --- Session state initialisation ---
    # "selected_segment" - stores the user's segment choice from Step 1
    # so it survives reruns when the user interacts with other widgets.
    if "selected_segment" not in st.session_state:
        st.session_state["selected_segment"] = "All"

    # "workflow_step" - tracks which step the user has completed.
    # Prevents Step 2 from displaying before Step 1 is confirmed.
    if "workflow_step" not in st.session_state:
        st.session_state["workflow_step"] = 1

    # "analysis_result" - caches the computation from Step 2 so
    # it does not recompute when unrelated widgets are changed.
    if "analysis_result" not in st.session_state:
        st.session_state["analysis_result"] = None

    st.sidebar.title("Navigation")
    # Sidebar reset for workflow
    if st.sidebar.button("Reset Workflow"):
        for key in ["selected_segment", "workflow_step", "analysis_result"]:
            if key in st.session_state:
                del st.session_state[key]
        st.experimental_rerun()
    page = st.sidebar.radio("Go to", ["Overview", "Trends", "Data Explorer"]) 

    if page == "Overview":
        overview()
        # --- Multi-step workflow example (persists in session_state) ---
        st.header("Workflow")

        # Step 1: select segment and confirm
        st.subheader("Step 1: Select Segment")
        segment = st.selectbox("Segment", ["All", "Enterprise", "Mid-Market", "SMB"], index=["All", "Enterprise", "Mid-Market", "SMB"].index(st.session_state.get("selected_segment", "All")))
        if st.button("Confirm Segment"):
            st.session_state["selected_segment"] = segment
            st.session_state["workflow_step"] = 2

        # Step 2: depends on Step 1 selection
        if st.session_state.get("workflow_step", 1) >= 2:
            st.subheader("Step 2: Analysis")
            chosen = st.session_state.get("selected_segment", "All")
            st.write(f"Analysing: {chosen}")
            # Example computation cached in session_state
            if st.session_state.get("analysis_result") is None:
                # simple placeholder analysis; if uploaded_df exists use it
                df = st.session_state.get("uploaded_df")
                if df is not None and not df.empty:
                    # compute a simple numeric summary for the segment
                    numeric = df.select_dtypes(include="number")
                    if not numeric.empty:
                        res = numeric.mean(numeric_only=True).to_dict()
                    else:
                        res = {"note": "no numeric columns"}
                else:
                    res = {"note": "no dataset uploaded"}
                st.session_state["analysis_result"] = res

            st.write(st.session_state.get("analysis_result"))
    elif page == "Trends":
        trends()
    elif page == "Data Explorer":
        data_explorer()


if __name__ == "__main__":
    main()
