import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk
import requests

# Page Config - Wide layout & Enterprise title
st.set_page_config(
    page_title="Operations Dashboard | Fleet AI Platform",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Custom CSS
styles_path = os.path.join(os.path.dirname(__file__), "styles.css")
if os.path.exists(styles_path):
    with open(styles_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

API_URL = os.getenv("API_URL", "http://localhost:8000")

# --- SIDEBAR NAVIGATION ---
st.sidebar.markdown(
    """
    <div style="padding: 10px 0px 20px 0px; text-align: center;">
        <h2 style="color: #2F6B45; font-family: 'Manrope', sans-serif; margin:0;">🚚 Fleet AI</h2>
        <p style="color: #666666; font-size: 0.8rem; margin-top:2px;">Smart Logistics Platform</p>
    </div>
    """,
    unsafe_allow_html=True
)

navigation = st.sidebar.radio(
    "Navigation Menu",
    [
        "Dashboard Overview",
        "Fleet Overview",
        "Vehicles",
        "Drivers",
        "Orders & Routing",
        "Live Map Tracking",
        "Predictive Maintenance",
        "Fuel Analytics",
        "Demand Forecasting",
        "AI Decision Center",
        "AI Copilot Chat",
        "Settings"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    <div style="padding: 10px; background-color: #F8F9FA; border-radius: 8px; border: 1px solid #E5E7EB;">
        <p style="font-size: 0.75rem; color: #666; margin: 0;"><b>System Status:</b> Operational</p>
        <p style="font-size: 0.75rem; color: #2E7D32; margin: 2px 0 0 0;">● PostgreSQL + PostGIS Ready</p>
    </div>
    """,
    unsafe_allow_html=True
)

# --- TOP HEADER BANNER ---
st.markdown(
    """
    <div class="welcome-banner">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div class="welcome-title">Good Morning, Fleet Manager</div>
                <div class="welcome-subtitle">Here is today's real-time operational summary & AI dispatch recommendations.</div>
            </div>
            <div style="text-align: right;">
                <span class="decision-badge" style="background-color: rgba(255,255,255,0.2); color: #fff;">
                    Live Telemetry Online
                </span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# --- SECTION 2: LARGE KPI CARDS ---
kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

with kpi_col1:
    st.markdown(
        """
        <div class="kpi-card">
            <div class="kpi-title">Active Fleet / In Transit</div>
            <div class="kpi-value">142 <span style="font-size: 1rem; font-weight: normal; color:#666;">/ 160</span></div>
            <div class="kpi-trend-positive">↑ 92.5% Utilization Rate</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with kpi_col2:
    st.markdown(
        """
        <div class="kpi-card">
            <div class="kpi-title">Today's Deliveries</div>
            <div class="kpi-value">1,284</div>
            <div class="kpi-trend-positive">↑ 98.4% On-Time Delivery</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with kpi_col3:
    st.markdown(
        """
        <div class="kpi-card">
            <div class="kpi-title">Avg. ETA Accuracy</div>
            <div class="kpi-value">94.8%</div>
            <div class="kpi-trend-positive">↑ 3.2% vs Last Week (±4 min)</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with kpi_col4:
    st.markdown(
        """
        <div class="kpi-card">
            <div class="kpi-title">Maintenance Alerts</div>
            <div class="kpi-value">3 <span style="font-size: 1rem; font-weight: normal; color:#D32F2F;">Action Needed</span></div>
            <div class="kpi-trend-negative">⚠️ Truck #204 Brake Wear</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<div style='margin-bottom: 24px;'></div>", unsafe_allow_html=True)

# --- MAIN WORKSPACE SPLIT (MAP + AI DECISION CENTER) ---
left_main, right_panel = st.columns([7, 3])

with left_main:
    st.markdown("<div class='section-header'>SECTION 3 — Live Interactive Fleet Map</div>", unsafe_allow_html=True)

    # Simulated Live Vehicle Coordinates (NYC sample cluster)
    vehicle_data = pd.DataFrame({
        'lat': [40.7128, 40.7306, 40.7589, 40.7061, 40.7484],
        'lon': [-74.0060, -73.9352, -73.9851, -74.0087, -73.9857],
        'vehicle_id': ['Truck #101', 'Van #204', 'Semi #305', 'Electric #402', 'Heavy #501'],
        'type': ['Medium Truck', 'Small Van', 'Container Truck', 'Electric Fleet', 'Heavy Truck'],
        'speed': [42, 35, 50, 28, 45],
        'health_score': [98, 72, 95, 99, 88]
    })

    # PyDeck Map View
    view_state = pdk.ViewState(
        latitude=40.7306,
        longitude=-73.9851,
        zoom=11,
        pitch=45
    )

    layer = pdk.Layer(
        "ScatterplotLayer",
        vehicle_data,
        get_position=["lon", "lat"],
        get_color="[47, 107, 69, 200]",
        get_radius=300,
        pickable=True
    )

    deck_map = pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        tooltip={"text": "{vehicle_id} ({type})\nSpeed: {speed} km/h | Health: {health_score}%"}
    )

    st.pydeck_chart(deck_map)

    # SECTION 5 — Route Optimization Summary
    st.markdown("<div class='section-header'>SECTION 5 — Route Optimization Performance</div>", unsafe_allow_html=True)
    
    col_opt1, col_opt2, col_opt3, col_opt4 = st.columns(4)
    col_opt1.metric("Distance Saved", "1,420 km", "14.2%")
    col_opt2.metric("Fuel Saved", "380 Liters", "12.8%")
    col_opt3.metric("Time Saved", "42 Hours", "18.5%")
    col_opt4.metric("CO₂ Reduction", "1.12 Tons", "-14.0%")

with right_panel:
    st.markdown("<div class='section-header'>SECTION 4 — AI Decision Center</div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="decision-card">
            <span class="decision-badge">Route Re-Optimization</span>
            <h4 style="margin: 8px 0 4px 0; font-size: 0.95rem;">Dynamic Delay Prevention</h4>
            <p style="font-size: 0.82rem; color: #666; margin-bottom: 8px;">
                Avoid I-95 North traffic congestion. Re-routing 12 container trucks will save 38 min avg.
            </p>
            <div style="font-size: 0.78rem; color: #2F6B45;"><b>Confidence:</b> 96% | <b>Savings:</b> $420</div>
        </div>

        <div class="decision-card alert">
            <span class="decision-badge" style="background: #FFF8E1; color: #F9A825;">Predictive Maintenance</span>
            <h4 style="margin: 8px 0 4px 0; font-size: 0.95rem;">Truck #204 Engine Temperature</h4>
            <p style="font-size: 0.82rem; color: #666; margin-bottom: 8px;">
                Vibration anomaly detected. Recommend routing to Depot B for brake inspection.
            </p>
            <div style="font-size: 0.78rem; color: #F9A825;"><b>RUL Remaining:</b> 140 km | <b>Risk:</b> High</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # SECTION 10 — AI Copilot Chat Interface Shell
    st.markdown("<div class='section-header'>SECTION 10 — AI Copilot</div>", unsafe_allow_html=True)
    prompt = st.text_input("Ask AI Logistics Assistant...", placeholder="e.g. Which truck should handle Order #541?")
    if prompt:
        st.info(f"🤖 **AI Agent Response:** Analyzing fleet position and model predictions for: *'{prompt}'*...")

st.markdown("<div style='margin-bottom: 30px;'></div>", unsafe_allow_html=True)

# --- LOWER DASHBOARD SECTIONS (FUEL & DEMAND ANALYTICS) ---
st.markdown("<div class='section-header'>SECTION 7 & 8 — Fleet Performance & Demand Forecast</div>", unsafe_allow_html=True)

col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    st.subheader("Fuel Consumption vs Prediction (Liters)")
    chart_data = pd.DataFrame({
        "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "Actual Fuel": [1200, 1150, 1310, 1280, 1400, 950, 800],
        "Predicted Fuel": [1220, 1140, 1290, 1300, 1380, 960, 810]
    })
    fig_fuel = px.line(chart_data, x="Day", y=["Actual Fuel", "Predicted Fuel"], color_discrete_sequence=["#2F6B45", "#90A4AE"])
    fig_fuel.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_fuel, use_container_width=True)

with col_chart2:
    st.subheader("Regional Delivery Demand Forecast")
    demand_data = pd.DataFrame({
        "Zone": ["North Depot", "South Hub", "East Port", "West Suburbs", "Central City"],
        "Orders Forecast": [450, 320, 680, 210, 890]
    })
    fig_demand = px.bar(demand_data, x="Zone", y="Orders Forecast", color_discrete_sequence=["#2F6B45"])
    fig_demand.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_demand, use_container_width=True)
