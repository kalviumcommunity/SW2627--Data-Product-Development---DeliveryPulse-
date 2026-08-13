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
