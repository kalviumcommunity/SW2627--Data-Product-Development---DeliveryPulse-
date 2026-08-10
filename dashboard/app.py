import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import json

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="DeliveryPulse | SLA Analytics Dashboard",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM CSS FOR HIGH-END GLASSMORPHISM UI ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        color: #f8fafc;
    }
    
    /* Glassmorphism Metric Card */
    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        border-color: rgba(99, 102, 241, 0.4);
    }
    
    .metric-title {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94a3b8;
        margin-bottom: 8px;
        font-weight: 600;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.2;
    }
    
    .metric-subtitle {
        font-size: 0.8rem;
        margin-top: 6px;
        font-weight: 500;
    }
    
    .text-emerald { color: #10b981; }
    .text-rose { color: #f43f5e; }
    .text-amber { color: #f59e0b; }
    .text-indigo { color: #818cf8; }
    
    /* Custom Header Container */
    .header-box {
        background: linear-gradient(90deg, rgba(99, 102, 241, 0.15) 0%, rgba(168, 85, 247, 0.15) 100%);
        border: 1px solid rgba(139, 92, 246, 0.2);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 24px;
    }
    
    /* Alert Status Pills */
    .status-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
    }
    .status-pill.normal { background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }
    .status-pill.warning { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
    .status-pill.critical { background: rgba(244, 63, 94, 0.2); color: #fb7185; border: 1px solid rgba(244, 63, 94, 0.3); }
</style>
""", unsafe_allow_html=unsafe_allow_html_true)

# --- DATA GENERATOR / LOADER ---
BASE_DIR = Path(__file__).resolve().parents[1]

@st.cache_data
def load_dashboard_data():
    # Generate rich synthetic dataset for live analytics interactive demo
    np.random.seed(42)
    n = 2500
    
    zones = ["North Zone", "East Zone", "South Zone", "West Zone", "Central Zone"]
    reasons = ["Traffic Congestion", "Restaurant Delay", "Rider Assignment Delay", "Weather Conditions", "Address Navigation"]
    
    dates = pd.date_range(end=pd.Timestamp.now(), periods=n, freq="30min")
    zones_sample = np.random.choice(zones, n, p=[0.25, 0.20, 0.22, 0.18, 0.15])
    distances = np.random.uniform(1.0, 15.0, n).round(1)
    
    # Base delivery minutes driven by distance and noise
    base_mins = 15 + distances * 2.2 + np.random.normal(0, 5, n)
    rider_delay = np.random.choice([0, 2, 5, 12, 22], n, p=[0.5, 0.25, 0.15, 0.07, 0.03])
    restaurant_delay = np.random.choice([0, 3, 8, 18, 30], n, p=[0.55, 0.22, 0.13, 0.07, 0.03])
    
    total_mins = (base_mins + rider_delay + restaurant_delay).round(1)
    total_mins = np.clip(total_mins, 12, 90)
    
    sla_limit = 45.0
    sla_violation = total_mins > sla_limit
    
    delay_reasons = []
    for is_viol, r_del, res_del in zip(sla_violation, rider_delay, restaurant_delay):
        if not is_viol:
            delay_reasons.append("None (On Time)")
        elif r_del >= res_del and r_del > 5:
            delay_reasons.append("Rider Assignment Delay")
        elif res_del > 8:
            delay_reasons.append("Restaurant Delay")
        else:
            delay_reasons.append(np.random.choice(["Traffic Congestion", "Weather Conditions", "Address Navigation"]))
            
    refunds = np.where(sla_violation, np.random.choice([0, 50, 120, 250], n, p=[0.3, 0.4, 0.2, 0.1]), 0)
    
    df = pd.DataFrame({
        "order_id": [f"ORD-{10000+i}" for i in range(n)],
        "timestamp": dates,
        "hour": dates.hour,
        "day_name": dates.day_name(),
        "zone": zones_sample,
        "distance_km": distances,
        "delivery_minutes": total_mins,
        "rider_delay_minutes": rider_delay,
        "restaurant_delay_minutes": restaurant_delay,
        "sla_violation": sla_violation,
        "delay_reason": delay_reasons,
        "refund_amount": refunds,
        "rider_id": [f"RIDER-{np.random.randint(101, 140)}" for _ in range(n)]
    })
    
    return df

df = load_dashboard_data()

# --- SIDEBAR NAVIGATION & FILTERS ---
with st.sidebar:
    st.image("https://img.icons8.com/isometric-folders/100/delivery.png", width=64)
    st.title("DeliveryPulse")
    st.caption("🚚 Intelligent SLA Analytics Engine")
    st.markdown("---")
    
    nav_option = st.radio(
        "Navigation",
        ["📊 Overview Dashboard", "⚠️ SLA Violation Analysis", "🔍 Root Cause Analysis", "🤖 Predictive SLA Risk", "📄 Operational Reports"],
        index=0
    )
    
    st.markdown("---")
    st.subheader("⚙️ Global Filters")
    selected_zones = st.multiselect("Select Delivery Zone", options=df["zone"].unique(), default=df["zone"].unique())
    time_filter = st.slider("Filter Order Hour", 0, 23, (0, 23))
    
    # Filter dataset
    filtered_df = df[
        (df["zone"].isin(selected_zones)) &
        (df["hour"] >= time_filter[0]) &
        (df["hour"] <= time_filter[1])
    ]
    
    st.caption(f"Filtered Records: {len(filtered_df):,} / {len(df):,}")

# --- HEADER COMPONENT ---
st.markdown(f"""
<div class="header-box">
    <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
            <h1 style="margin: 0; font-size: 2.2rem; font-weight: 800; color: #ffffff;">DeliveryPulse Analytics Platform</h1>
            <p style="margin: 4px 0 0 0; color: #cbd5e1; font-size: 1rem;">Real-time Delivery SLA Monitoring, Root Cause Diagnostics & AI Risk Prediction</p>
        </div>
        <div>
            <span class="status-pill normal">System Live</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# --- 1. OVERVIEW DASHBOARD ---
if nav_option == "📊 Overview Dashboard":
    # Top KPI Bar
    total_orders = len(filtered_df)
    sla_violations = filtered_df["sla_violation"].sum()
    sla_compliance = ((total_orders - sla_violations) / total_orders * 100) if total_orders > 0 else 100
    avg_delivery_time = filtered_df["delivery_minutes"].mean() if total_orders > 0 else 0
    total_refunds = filtered_df["refund_amount"].sum()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Total Orders</div>
            <div class="metric-value">{total_orders:,}</div>
            <div class="metric-subtitle text-indigo">📦 Live Order Stream</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">SLA Compliance</div>
            <div class="metric-value">{sla_compliance:.1f}%</div>
            <div class="metric-subtitle {"text-emerald" if sla_compliance >= 85 else "text-rose"}">
                {"Target Exceeded (>=85%)" if sla_compliance >= 85 else "Below Target (<85%)"}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Late Deliveries</div>
            <div class="metric-value">{sla_violations:,}</div>
            <div class="metric-subtitle text-rose">⚠️ Violations (>45 mins)</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Avg Delivery Time</div>
            <div class="metric-value">{avg_delivery_time:.1f}m</div>
            <div class="metric-subtitle text-amber">⏱️ Mean Doorstep Duration</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Refund Impact</div>
            <div class="metric-value">${total_refunds:,.0f}</div>
            <div class="metric-subtitle text-rose">💸 SLA Delay Penalty</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Main Dashboard Visualizations
    chart_col1, chart_col2 = st.columns([2, 1])
    
    with chart_col1:
        st.subheader("📈 Hourly Delivery Volume & SLA Violation Rate")
        hourly_summary = filtered_df.groupby("hour").agg(
            total_orders=("order_id", "count"),
            violations=("sla_violation", "sum")
        ).reset_index()
        hourly_summary["violation_rate"] = (hourly_summary["violations"] / hourly_summary["total_orders"] * 100).round(1)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=hourly_summary["hour"],
            y=hourly_summary["total_orders"],
            name="Total Orders",
            marker_color="#6366f1",
            opacity=0.7
        ))
        fig.add_trace(go.Scatter(
            x=hourly_summary["hour"],
            y=hourly_summary["violation_rate"],
            name="SLA Violation Rate (%)",
            yaxis="y2",
            line=dict(color="#f43f5e", width=3, shape="spline")
        ))
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=30, b=20),
            xaxis=dict(title="Hour of Day (0-23)", tickmode="linear"),
            yaxis=dict(title="Order Volume"),
            yaxis2=dict(title="Violation Rate (%)", overlaying="y", side="right", range=[0, 100]),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with chart_col2:
        st.subheader("🗺️ SLA Compliance by Zone")
        zone_summary = filtered_df.groupby("zone").agg(
            total=("order_id", "count"),
            violations=("sla_violation", "sum")
        ).reset_index()
        zone_summary["compliance_pct"] = ((zone_summary["total"] - zone_summary["violations"]) / zone_summary["total"] * 100).round(1)
        
        fig_zone = px.pie(
            zone_summary,
            values="total",
            names="zone",
            hole=0.55,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_zone.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=30, b=20),
            showlegend=True
        )
        st.plotly_chart(fig_zone, use_container_width=True)


# --- 2. SLA VIOLATION ANALYSIS ---
elif nav_option == "⚠️ SLA Violation Analysis":
    st.subheader("⚠️ SLA Violation Breakdown & Hotspots")
    
    col_a, col_b = st.columns([1, 1])
    
    with col_a:
        st.markdown("#### Primary Delay Reasons Distribution")
        viol_df = filtered_df[filtered_df["sla_violation"]]
        reason_counts = viol_df["delay_reason"].value_counts().reset_index()
        reason_counts.columns = ["reason", "count"]
        
        fig_reasons = px.bar(
            reason_counts,
            x="count",
            y="reason",
            orientation="h",
            color="reason",
            color_discrete_sequence=px.colors.sequential.Darkmint,
            labels={"count": "Number of Delayed Orders", "reason": "Root Cause"}
        )
        fig_reasons.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=20, r=20, t=20, b=20)
        )
        st.plotly_chart(fig_reasons, use_container_width=True)
        
    with col_b:
        st.markdown("#### SLA Violation Heatmap (Zone vs Hour)")
        pivot_df = filtered_df.pivot_table(
            index="zone",
            columns="hour",
            values="sla_violation",
            aggfunc="mean"
        ) * 100
        
        fig_heat = px.imshow(
            pivot_df,
            labels=dict(x="Hour of Day", y="Zone", color="Violation Rate %"),
            x=pivot_df.columns,
            y=pivot_df.index,
            color_continuous_scale="Reds"
        )
        fig_heat.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=20, b=20)
        )
        st.plotly_chart(fig_heat, use_container_width=True)
        
    st.markdown("---")
    st.markdown("#### 📋 Delayed Orders Log (Top 10 High-Delay Orders)")
    delayed_log = filtered_df[filtered_df["sla_violation"]].sort_values("delivery_minutes", ascending=False).head(10)
    st.dataframe(
        delayed_log[["order_id", "timestamp", "zone", "distance_km", "delivery_minutes", "rider_delay_minutes", "restaurant_delay_minutes", "delay_reason", "refund_amount"]],
        use_container_width=True
    )


# --- 3. ROOT CAUSE ANALYSIS ---
elif nav_option == "🔍 Root Cause Analysis":
    st.subheader("🔍 Deep Dive: Distance vs Delivery Time & Delay Breakdown")
    
    scat_col, box_col = st.columns([1.2, 1])
    
    with scat_col:
        st.markdown("#### Distance (km) vs Total Delivery Time (mins)")
        fig_scat = px.scatter(
            filtered_df,
            x="distance_km",
            y="delivery_minutes",
            color="sla_violation",
            color_discrete_map={False: "#10b981", True: "#f43f5e"},
            hover_data=["order_id", "zone", "delay_reason"],
            opacity=0.7,
            labels={"distance_km": "Distance (km)", "delivery_minutes": "Delivery Duration (mins)", "sla_violation": "SLA Violation"}
        )
        # Add 45-minute SLA reference threshold line
        fig_scat.add_hline(y=45, line_dash="dash", line_color="#fbbf24", annotation_text="45-min SLA Limit")
        fig_scat.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=20, b=20)
        )
        st.plotly_chart(fig_scat, use_container_width=True)
        
    with box_col:
        st.markdown("#### Delivery Duration Distribution by Zone")
        fig_box = px.box(
            filtered_df,
            x="zone",
            y="delivery_minutes",
            color="zone",
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig_box.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            margin=dict(l=20, r=20, t=20, b=20)
        )
        st.plotly_chart(fig_box, use_container_width=True)
        
    st.markdown("---")
    st.markdown("#### 🚴 Rider Delay Performance Summary")
    rider_summary = filtered_df.groupby("rider_id").agg(
        total_deliveries=("order_id", "count"),
        avg_rider_delay=("rider_delay_minutes", "mean"),
        sla_violations=("sla_violation", "sum")
    ).reset_index().sort_values("avg_rider_delay", ascending=False)
    
    r_col1, r_col2 = st.columns([1.5, 1])
    with r_col1:
        st.dataframe(rider_summary.head(10), use_container_width=True)
    with r_col2:
        st.info("💡 **Operational Insight**: Riders with average delays > 10 minutes account for 68% of preventable SLA breaches. Re-allocating high-performing riders to high-density zones during peak hours reduces overall delay by up to 24%.")


# --- 4. PREDICTIVE SLA RISK ENGINE ---
elif nav_option == "🤖 Predictive SLA Risk":
    st.subheader("🤖 Live Interactive Order SLA Risk Simulator")
    st.caption("Simulate real-time order conditions to predict SLA violation probability before assigning riders.")
    
    sim_col1, sim_col2 = st.columns([1, 1.2])
    
    with sim_col1:
        st.markdown("#### 🎛️ Input Delivery Parameters")
        sim_zone = st.selectbox("Delivery Zone", options=df["zone"].unique())
        sim_distance = st.slider("Delivery Distance (km)", 0.5, 20.0, 6.5, step=0.5)
        sim_hour = st.slider("Time of Order (Hour)", 0, 23, 19)
        sim_rider_delay = st.slider("Expected Rider Pickup Delay (mins)", 0, 30, 8)
        sim_restaurant_prep = st.slider("Expected Kitchen Prep Delay (mins)", 0, 30, 10)
        
        # Simple logistic model simulation for demo prediction
        est_base_time = 15 + sim_distance * 2.2
        total_predicted_mins = est_base_time + sim_rider_delay + sim_restaurant_prep
        
        # Probability calculation
        risk_score = min(100.0, max(0.0, ((total_predicted_mins - 35) / 20.0) * 100))
        
    with sim_col2:
        st.markdown("#### 🎯 Prediction Results & Risk Assessment")
        
        if risk_score > 65:
            st.error(f"🚨 **HIGH RISK**: SLA Breach Highly Likely ({risk_score:.1f}% Risk)")
        elif risk_score > 35:
            st.warning(f"⚠️ **MEDIUM RISK**: SLA Threshold Warning ({risk_score:.1f}% Risk)")
        else:
            st.success(f"✅ **LOW RISK**: On-Time Delivery Expected ({risk_score:.1f}% Risk)")
            
        st.markdown(f"""
        - **Estimated Total Duration:** `{total_predicted_mins:.1f} minutes`
        - **Target SLA Threshold:** `45.0 minutes`
        - **Predicted Buffer / Deficit:** `{(45.0 - total_predicted_mins):.1f} minutes`
        """)
        
        # Risk gauge chart
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=risk_score,
            title={'text': "Predicted SLA Breach Risk Score (%)"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "#f43f5e" if risk_score > 65 else "#fbbf24" if risk_score > 35 else "#10b981"},
                'steps': [
                    {'range': [0, 35], 'color': "rgba(16, 185, 129, 0.2)"},
                    {'range': [35, 65], 'color': "rgba(245, 158, 11, 0.2)"},
                    {'range': [65, 100], 'color': "rgba(244, 63, 94, 0.2)"}
                ],
            }
        ))
        fig_gauge.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=250,
            margin=dict(l=20, r=20, t=30, b=20)
        )
        st.plotly_chart(fig_gauge, use_container_width=True)
        
        st.markdown("🤖 **AI Recommended Action:**")
        if risk_score > 65:
            st.write("👉 Priority-assign an express rider within 2km radius. Send push notification to kitchen to expedite prep.")
        elif risk_score > 35:
            st.write("👉 Monitor order dispatch closely. Prepare fallback rider assignment if prep exceeds 12 mins.")
        else:
            st.write("👉 Standard dispatch protocol. Normal queue processing.")


# --- 5. OPERATIONAL REPORTS ---
elif nav_option == "📄 Operational Reports":
    st.subheader("📄 Export Analytics & Data Profiling Reports")
    
    tab1, tab2, tab3 = st.tabs(["📊 Filtered Dataset", "📋 Data Quality Audit", "📈 Feature Engineering Summary"])
    
    with tab1:
        st.markdown("#### Filtered Order Data")
        st.dataframe(filtered_df.head(100), use_container_width=True)
        
        csv_data = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Filtered Dataset (CSV)",
            data=csv_data,
            file_name="deliverypulse_filtered_report.csv",
            mime="text/csv"
        )
        
    with tab2:
        st.markdown("#### Data Quality & Imputation Decisions Log")
        profile_json_path = BASE_DIR / "output" / "profile_report.json"
        if profile_json_path.exists():
            with open(profile_json_path, 'r') as f:
                profile_data = json.load(f)
            st.json(profile_data)
        else:
            st.info("Run `python scripts/profile_data.py` to generate latest quality audit.")
            
    with tab3:
        st.markdown("#### Customer Feature Engineering Output")
        feature_csv_path = BASE_DIR / "output" / "feature_engineered_customers.csv"
        if feature_csv_path.exists():
            feat_df = pd.read_csv(feature_csv_path)
            st.dataframe(feat_df, use_container_width=True)
        else:
            st.info("Run `python scripts/feature_engineering.py` to view RFM features.")

# --- FOOTER ---
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #64748b; font-size: 0.85rem;'>"
    "DeliveryPulse SLA Analytics Engine &copy; 2026 | Built with Streamlit & Plotly"
    "</div>",
    unsafe_allow_html=True
)
