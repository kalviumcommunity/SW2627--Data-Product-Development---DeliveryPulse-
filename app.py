import streamlit as st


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
        st.write("Data table placeholder")

    st.divider()

    with st.expander("Export Options"):
        st.write("CSV export and scheduled export options will be available here.")


def main():
    st.set_page_config(page_title="Analytics Dashboard", layout="wide")

    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Overview", "Trends", "Data Explorer"]) 

    if page == "Overview":
        overview()
    elif page == "Trends":
        trends()
    elif page == "Data Explorer":
        data_explorer()


if __name__ == "__main__":
    main()
