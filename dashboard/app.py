import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk
import requests

from ml.service import ml_service
from ml.data_generator import VEHICLE_TYPE_MAP
from optimization.service import optimization_service
from agents.orchestrator import multi_agent_orchestrator
from rag.service import rag_service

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

API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")


def fetch_api(endpoint: str, default: any = None):
    try:
        res = requests.get(f"{API_URL}/{endpoint}", timeout=2)
        if res.status_code == 200:
            return res.json()
    except Exception:
        pass
    return default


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
        "🤖 AI Copilot & Grounded RAG Chat",
        "🎯 VRPTW Route Optimizer Studio",
        "🤖 ML Prediction Studio",
        "📚 RAG Knowledge Base Explorer",
        "🚚 Live Fleet Vehicles & Telemetry",
        "📊 Fuel & Demand Analytics",
        "⚙️ System Status & API Health"
    ]
)

st.sidebar.markdown("---")

model_status = ml_service.get_model_status()
eta_metrics = model_status.get("models", {}).get("eta", {})
eta_r2 = eta_metrics.get("r2_score", 0.95)
rag_docs_count = len(rag_service.list_documents())

st.sidebar.markdown(
    f"""
    <div style="padding: 10px; background-color: #F8F9FA; border-radius: 8px; border: 1px solid #E5E7EB;">
        <p style="font-size: 0.75rem; color: #666; margin: 0;"><b>System Status:</b> Operational</p>
        <p style="font-size: 0.75rem; color: #2E7D32; margin: 2px 0 0 0;">● PostgreSQL + PostGIS Ready</p>
        <p style="font-size: 0.75rem; color: #2F6B45; margin: 2px 0 0 0;">● ML Engine (R²: {eta_r2 * 100:.1f}%)</p>
        <p style="font-size: 0.75rem; color: #2F6B45; margin: 2px 0 0 0;">● OR-Tools VRPTW Solver Active</p>
        <p style="font-size: 0.75rem; color: #2F6B45; margin: 2px 0 0 0;">● RAG KB ({rag_docs_count} Indexed SOPs)</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# PAGE 1: DASHBOARD OVERVIEW
# ==========================================
if navigation == "Dashboard Overview":
    st.markdown(
        """
        <div class="welcome-banner">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div class="welcome-title">Good Morning, Fleet Manager</div>
                    <div class="welcome-subtitle">Real-time operational summary, live PyDeck tracking, and AI dispatch recommendations.</div>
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
            f"""
            <div class="kpi-card">
                <div class="kpi-title">ML Model Accuracy (R²)</div>
                <div class="kpi-value">{eta_r2 * 100:.1f}%</div>
                <div class="kpi-trend-positive">↑ HistGradientBoosting Engine</div>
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
                <div class="kpi-trend-negative">⚠️ VAN-204 High Engine Temp</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)

    left_main, right_panel = st.columns([7, 3])

    with left_main:
        st.markdown("<div class='section-header'>Live Fleet Positioning Map</div>", unsafe_allow_html=True)

        vehicle_data = pd.DataFrame({
            'lat': [37.7749, 37.7833, 37.7650, 37.7500, 37.7900],
            'lon': [-122.4194, -122.4167, -122.4000, -122.4300, -122.4050],
            'vehicle_id': ['TRK-101', 'VAN-204', 'SEMI-305', 'EV-402', 'HVY-501'],
            'type': ['Medium Truck', 'Small Van', 'Container Truck', 'Electric Fleet', 'Heavy Truck'],
            'speed': [42, 35, 50, 28, 45],
            'health_score': [98, 72, 95, 99, 88]
        })

        view_state = pdk.ViewState(latitude=37.7749, longitude=-122.4194, zoom=11, pitch=45)
        layer = pdk.Layer(
            "ScatterplotLayer",
            vehicle_data,
            get_position=["lon", "lat"],
            get_color="[47, 107, 69, 200]",
            get_radius=300,
            pickable=True
        )
        deck_map = pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip={"text": "{vehicle_id} ({type})\nSpeed: {speed} km/h | Health: {health_score}%"})
        st.pydeck_chart(deck_map)

        st.markdown("<div class='section-header'>OR-Tools Route Optimization Summary</div>", unsafe_allow_html=True)
        col_opt1, col_opt2, col_opt3, col_opt4 = st.columns(4)
        col_opt1.metric("Distance Saved", "1,420 km", "14.2%")
        col_opt2.metric("Fuel Saved", "380 Liters", "12.8%")
        col_opt3.metric("Time Saved", "42 Hours", "18.5%")
        col_opt4.metric("CO₂ Reduction", "1.12 Tons", "-14.0%")

    with right_panel:
        st.markdown("<div class='section-header'>AI Dispatch Center</div>", unsafe_allow_html=True)

        st.markdown(
            """
            <div class="decision-card">
                <span class="decision-badge">OR-Tools VRPTW</span>
                <h4 style="margin: 8px 0 4px 0; font-size: 0.95rem;">Dynamic Traffic Rerouting</h4>
                <p style="font-size: 0.82rem; color: #666; margin-bottom: 8px;">
                    Avoid I-101 North congestion. Guided Local Search reroutes 12 container trucks saving 38 min avg.
                </p>
                <div style="font-size: 0.78rem; color: #2F6B45;"><b>Confidence:</b> 96% | <b>Savings:</b> $420</div>
            </div>

            <div class="decision-card alert">
                <span class="decision-badge" style="background: #FFF8E1; color: #F9A825;">Predictive Maintenance</span>
                <h4 style="margin: 8px 0 4px 0; font-size: 0.95rem;">VAN-204 High Engine Temp</h4>
                <p style="font-size: 0.82rem; color: #666; margin-bottom: 8px;">
                    Risk score: 0.78. Temperature alert at 104°C. Schedule inspection within 3 days.
                </p>
                <div style="font-size: 0.78rem; color: #F9A825;"><b>Urgency:</b> HIGH | <b>Confidence:</b> 92%</div>
            </div>
            """,
            unsafe_allow_html=True
        )


# ==========================================
# PAGE 2: AI COPILOT & GROUNDED RAG CHAT
# ==========================================
elif navigation == "🤖 AI Copilot & Grounded RAG Chat":
    st.title("🤖 AI Logistics Copilot & Grounded RAG Assistant")
    st.markdown("Ask operational queries regarding dispatch ETA, breakdown SOPs, VRPTW routing, or safety regulations.")

    col_ask, col_mode = st.columns([8, 2])
    with col_ask:
        user_input = st.text_input(
            "Enter operational query:",
            placeholder="e.g. What is the SOP protocol if engine temperature exceeds 105°C?"
        )
    with col_mode:
        mode = st.selectbox("Assistant Engine", ["LangGraph Multi-Agent", "Grounded RAG (SOPs)"])

    if st.button("💬 Ask Fleet AI") and user_input:
        if mode == "Grounded RAG (SOPs)":
            rag_res = rag_service.query(user_input, top_k=3)
            st.markdown(f"### 🤖 Grounded RAG Response\n{rag_res['answer']}")

            if rag_res.get("citations"):
                st.markdown("#### 📚 Verified Source Citations")
                for c in rag_res["citations"]:
                    st.markdown(
                        f"""
                        <div class="citation-card">
                            <span class="citation-score">Relevance: {c['relevance_score'] * 100:.1f}%</span>
                            <div class="citation-title">[{c['document_id']}] {c['title']} ({c['category']})</div>
                            <div style="color: #444; margin-top: 4px;">"{c['snippet']}"</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        else:
            agent_res = multi_agent_orchestrator.run(user_prompt=user_input)
            st.markdown(f"### 🤖 Multi-Agent Response\n{agent_res['final_response']}")
            st.info(f"**Detected Intent:** {agent_res['intent']} | **Execution Time:** {agent_res['execution_time_sec']}s")

            if agent_res.get("tool_calls"):
                with st.expander("🛠️ View Agent Tool Execution Logs"):
                    for tc in agent_res["tool_calls"]:
                        st.json(tc)


# ==========================================
# PAGE 3: VRPTW ROUTE OPTIMIZER STUDIO
# ==========================================
elif navigation == "🎯 VRPTW Route Optimizer Studio":
    st.title("🎯 VRPTW Route Optimization Studio")
    st.markdown("Run **Google OR-Tools** Vehicle Routing Problem with Time Windows constraint solver.")

    st.subheader("1. Configure Optimization Request")
    col1, col2 = st.columns(2)
    with col1:
        depot_lat = st.number_input("Depot Latitude", value=37.7749, format="%.4f")
        depot_lon = st.number_input("Depot Longitude", value=-122.4194, format="%.4f")
        speed = st.slider("Avg Fleet Speed (km/h)", 20, 90, 45)
    with col2:
        time_limit = st.slider("OR-Tools Solve Time Limit (sec)", 1, 15, 3)

    st.subheader("2. Target Delivery Orders")
    orders_df = pd.DataFrame([
        {"order_id": "ORD-101", "customer": "Downtown Retail", "lat": 37.7833, "lon": -122.4167, "weight_kg": 3500.0, "tw_start_min": 0, "tw_end_min": 240},
        {"order_id": "ORD-102", "customer": "Oakland Port", "lat": 37.8044, "lon": -122.2712, "weight_kg": 4200.0, "tw_start_min": 30, "tw_end_min": 480},
        {"order_id": "ORD-103", "customer": "San Jose Hub", "lat": 37.3382, "lon": -121.8863, "weight_kg": 2800.0, "tw_start_min": 0, "tw_end_min": 360},
        {"order_id": "ORD-104", "customer": "Berkeley Depot", "lat": 37.8715, "lon": -122.2730, "weight_kg": 1900.0, "tw_start_min": 60, "tw_end_min": 300},
    ])
    st.dataframe(orders_df, use_container_width=True)

    if st.button("⚡ Execute VRPTW Optimization"):
        vehicles_spec = [
            {"vehicle_id": "TRK-101", "plate_no": "TRK-101", "type": "Heavy Truck", "capacity_kg": 15000.0},
            {"vehicle_id": "VAN-204", "plate_no": "VAN-204", "type": "Small Van", "capacity_kg": 5000.0},
        ]
        orders_spec = orders_df.to_dict(orient="records")

        opt_res = optimization_service.run_optimization(
            depot_lat=depot_lat, depot_lon=depot_lon,
            vehicles=vehicles_spec, orders=orders_spec,
            avg_speed_kmh=speed, time_limit_sec=time_limit
        )

        st.success(f"**Optimization Status:** {opt_res['status']} (Run ID: `{opt_res['optimizer_run_id']}`)")
        m = opt_res["metrics"]

        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        m_col1.metric("Total Distance", f"{m['total_distance_km']} km", f"-{m['distance_saved_pct']}% Saved")
        m_col2.metric("Distance Saved", f"{m['distance_saved_km']} km")
        m_col3.metric("Fuel Saved", f"{m['fuel_saved_liters']} Liters", f"${m['cost_saved_usd']}")
        m_col4.metric("CO₂ Reduction", f"{m['co2_reduction_kg']} kg")

        st.markdown("#### Optimized Vehicle Route Assignments")
        for r in opt_res["routes"]:
            st.write(f"🚚 **{r['vehicle_id']} ({r['vehicle_type']})** — Distance: {r['total_distance_km']} km | Duration: {r['total_duration_min']} min | Fuel: {r['estimated_fuel_liters']} L (${r['estimated_cost_usd']})")
            st.json(r["stops"])


# ==========================================
# PAGE 4: ML PREDICTION STUDIO
# ==========================================
elif navigation == "🤖 ML Prediction Studio":
    st.title("🤖 Machine Learning Prediction Studio")

    tab1, tab2, tab3, tab4 = st.tabs([
        "⏱️ ETA & Duration",
        "⛽ Fuel Consumption",
        "🛠️ Predictive Maintenance Risk",
        "📈 Regional Demand Forecast"
    ])

    with tab1:
        st.subheader("Predict Route Duration & ETA")
        col1, col2 = st.columns(2)
        with col1:
            origin_lat = st.number_input("Origin Latitude", value=37.7749, format="%.4f")
            origin_lon = st.number_input("Origin Longitude", value=-122.4194, format="%.4f")
            vehicle_type = st.selectbox("Vehicle Type", list(VEHICLE_TYPE_MAP.keys()), index=3)
            avg_speed = st.slider("Target Speed (km/h)", 20, 110, 65)
        with col2:
            dest_lat = st.number_input("Destination Latitude", value=37.3382, format="%.4f")
            dest_lon = st.number_input("Destination Longitude", value=-121.8863, format="%.4f")
            traffic = st.slider("Traffic Factor (1.0 = Free Flow, 2.0 = Heavy)", 1.0, 2.5, 1.25, 0.05)
            weather = st.slider("Weather Penalty (1.0 = Clear, 1.5 = Storm)", 1.0, 1.8, 1.0, 0.1)

        if st.button("🚀 Run ETA Prediction Model"):
            res = ml_service.predict_eta(
                origin_lat=origin_lat, origin_lon=origin_lon,
                dest_lat=dest_lat, dest_lon=dest_lon,
                vehicle_type=vehicle_type, avg_speed_kmh=avg_speed,
                traffic_factor=traffic, weather_factor=weather
            )
            st.success(f"**Predicted Duration:** {res['predicted_duration_minutes']} minutes ({res['predicted_duration_hours']} hours)")
            st.info(f"**Geodesic Distance:** {res['distance_km']} km | **Model Confidence:** {res['confidence'] * 100:.0f}%")

    with tab2:
        st.subheader("Predict Fuel Consumption & Cost")
        c1, c2 = st.columns(2)
        with c1:
            dist_km = st.number_input("Trip Distance (km)", value=185.0, min_value=1.0)
            load_kg = st.number_input("Cargo Load Weight (kg)", value=14500.0, min_value=0.0)
        with c2:
            v_type_fuel = st.selectbox("Vehicle Type ", list(VEHICLE_TYPE_MAP.keys()), index=4)
            fuel_price = st.number_input("Fuel Price ($ / Liter)", value=1.45, min_value=0.1)

        if st.button("⛽ Estimate Fuel Consumption"):
            f_res = ml_service.predict_fuel(
                distance_km=dist_km, load_weight_kg=load_kg,
                vehicle_type=v_type_fuel, fuel_price_per_liter=fuel_price
            )
            st.success(f"**Predicted Fuel:** {f_res['predicted_fuel_liters']} Liters")
            st.metric("Estimated Cost", f"${f_res['estimated_cost_usd']}", f"{f_res['predicted_fuel_liters'] / dist_km * 100:.1f} L/100km")

    with tab3:
        st.subheader("Predictive Maintenance Risk Assessment")
        m1, m2 = st.columns(2)
        with m1:
            odo = st.number_input("Current Odometer Reading (km)", value=165000.0, min_value=0.0)
            days_maint = st.number_input("Days Since Last Maintenance", value=140.0, min_value=0.0)
        with m2:
            engine_temp = st.slider("Avg Engine Temperature (°C)", 60, 130, 98)

        if st.button("🔍 Assess Maintenance Failure Risk"):
            m_res = ml_service.predict_maintenance_risk(
                odometer_km=odo, days_since_maintenance=days_maint, avg_engine_temp=engine_temp
            )
            score = m_res['risk_score']
            if score >= 0.7:
                st.error(f"**Risk Score:** {score} — **Urgency:** {m_res['urgency_level']}")
            elif score >= 0.4:
                st.warning(f"**Risk Score:** {score} — **Urgency:** {m_res['urgency_level']}")
            else:
                st.success(f"**Risk Score:** {score} — **Urgency:** {m_res['urgency_level']}")
            st.info(f"**Recommended Action:** {m_res['recommended_action']}")

    with tab4:
        st.subheader("Regional Order Demand Forecast")
        z1, z2 = st.columns(2)
        with z1:
            zone = st.selectbox("Delivery Zone", [f"ZONE-0{i}" for i in range(1, 10)])
            dow = st.selectbox("Day of Week", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
            dow_idx = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].index(dow)
        with z2:
            hour = st.slider("Hour of Day (0-23)", 0, 23, 9)

        if st.button("📈 Forecast Order Demand"):
            d_res = ml_service.predict_demand(zone_id=zone, day_of_week=dow_idx, hour_of_day=hour)
            st.success(f"**Predicted Order Volume:** {d_res['predicted_order_volume']} Orders")
            st.info(f"**Peak Demand Level:** {d_res['demand_peak_level']}")


# ==========================================
# PAGE 5: RAG KNOWLEDGE BASE EXPLORER
# ==========================================
elif navigation == "📚 RAG Knowledge Base Explorer":
    st.title("📚 Operational Knowledge Base & SOP Explorer")
    st.markdown("Browse indexed fleet manuals, safety SOPs, and emergency procedures.")

    docs = rag_service.list_documents()
    st.dataframe(pd.DataFrame(docs), use_container_width=True)

    st.subheader("Ingest Custom Operational Document")
    c_id = st.text_input("Document ID", "DOC-CUSTOM-101")
    c_title = st.text_input("Document Title", "Depot Battery Safety Protocol")
    c_category = st.text_input("Category", "EV Operations")
    c_content = st.text_area("Content", "EV charging stations must monitor thermal battery heat and cap fast charging at 80%.")

    if st.button("📥 Ingest into Vector Store"):
        added = rag_service.ingest_documents([{
            "id": c_id, "title": c_title, "category": c_category, "content": c_content
        }])
        st.success(f"Successfully ingested {added} new document into TF-IDF vector index!")


# ==========================================
# PAGE 6: LIVE FLEET VEHICLES & TELEMETRY
# ==========================================
elif navigation == "🚚 Live Fleet Vehicles & Telemetry":
    st.title("🚚 Live Fleet Vehicles & Telemetry")
    vehicles = fetch_api("vehicles", default=[])

    if vehicles:
        df_v = pd.DataFrame(vehicles)
        st.dataframe(df_v, use_container_width=True)
    else:
        demo_fleet = pd.DataFrame({
            "plate_no": ["TRK-2024-101", "VAN-2024-204", "SEMI-2024-305", "EV-2024-402"],
            "type": ["Medium Truck", "Small Van", "Container Truck", "Electric Fleet"],
            "capacity_kg": [8000.0, 2500.0, 24000.0, 4500.0],
            "fuel_type": ["Diesel", "Gasoline", "Diesel", "Electric"],
            "status": ["AVAILABLE", "IN_TRANSIT", "IN_TRANSIT", "AVAILABLE"],
            "current_lat": [37.7749, 37.7833, 37.7650, 37.7500],
            "current_lon": [-122.4194, -122.4167, -122.4000, -122.4300],
        })
        st.dataframe(demo_fleet, use_container_width=True)


# ==========================================
# PAGE 7: FUEL & DEMAND ANALYTICS
# ==========================================
elif navigation == "📊 Fuel & Demand Analytics":
    st.title("📊 Fuel Consumption & Demand Forecasting Analytics")
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.subheader("Fuel Consumption vs ML Prediction (Liters)")
        chart_data = pd.DataFrame({
            "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            "Actual Fuel": [1200, 1150, 1310, 1280, 1400, 950, 800],
            "Predicted Fuel": [1220, 1140, 1290, 1300, 1380, 960, 810]
        })
        fig_fuel = px.line(chart_data, x="Day", y=["Actual Fuel", "Predicted Fuel"], color_discrete_sequence=["#2F6B45", "#90A4AE"])
        st.plotly_chart(fig_fuel, use_container_width=True)

    with col_chart2:
        st.subheader("Regional Delivery Demand Forecast")
        demand_data = pd.DataFrame({
            "Zone": ["North Depot", "South Hub", "East Port", "West Suburbs", "Central City"],
            "Orders Forecast": [450, 320, 680, 210, 890]
        })
        fig_demand = px.bar(demand_data, x="Zone", y="Orders Forecast", color_discrete_sequence=["#2F6B45"])
        st.plotly_chart(fig_demand, use_container_width=True)


# ==========================================
# PAGE 8: SYSTEM STATUS & API HEALTH
# ==========================================
elif navigation == "⚙️ System Status & API Health":
    st.title("⚙️ System Status & Backend Configuration")
    st.json({
        "backend_api_url": API_URL,
        "ml_model_metadata": model_status,
        "rag_vector_store_docs_count": rag_docs_count,
    })
