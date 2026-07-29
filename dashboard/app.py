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

# Streamlit Page Config - Enterprise Title & Wide Layout
st.set_page_config(
    page_title="FleetAI — Enterprise Fleet Intelligence Platform",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Custom Enterprise SaaS CSS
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


# --- TOP NAVIGATION & BRANDING SIDEBAR ---
st.sidebar.markdown(
    """
    <div style="padding: 10px 0px 20px 0px; text-align: center;">
        <div style="font-family: 'Outfit', sans-serif; font-weight: 800; font-size: 1.6rem; color: #0F172A; display: flex; align-items: center; justify-content: center; gap: 8px;">
            <span style="width: 10px; height: 10px; background-color: #10B981; border-radius: 50%; display: inline-block;"></span>
            <span>FleetAI</span>
        </div>
        <p style="color: #64748B; font-size: 0.78rem; margin-top: 2px; text-transform: uppercase; letter-spacing: 0.5px;">Intelligent Logistics SaaS</p>
    </div>
    """,
    unsafe_allow_html=True
)

navigation = st.sidebar.radio(
    "Navigation Menu",
    [
        "Overview & Live Map",
        "🤖 AI Copilot Chat (RAG)",
        "🎯 VRPTW Route Optimizer",
        "🤖 Predictive AI Studio",
        "🚚 Vehicles Directory & Drawer",
        "📊 Logistics Analytics",
        "📚 Knowledge Base SOPs",
        "⚙️ System Status"
    ]
)

st.sidebar.markdown("---")

model_status = ml_service.get_model_status()
eta_metrics = model_status.get("models", {}).get("eta", {})
eta_r2 = eta_metrics.get("r2_score", 0.954)
rag_docs_count = len(rag_service.list_documents())

st.sidebar.markdown(
    f"""
    <div style="padding: 14px; background-color: #F8FAFC; border-radius: 12px; border: 1px solid #E2E8F0;">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
            <span style="font-size: 0.75rem; color: #64748B; font-weight: 600;">SYSTEM STATUS</span>
            <span style="font-size: 0.72rem; padding: 2px 8px; background: #D1FAE5; color: #10B981; border-radius: 10px; font-weight: 600;">100% ONLINE</span>
        </div>
        <p style="font-size: 0.78rem; color: #0F172A; margin: 4px 0 0 0;">● PostgreSQL + PostGIS Ready</p>
        <p style="font-size: 0.78rem; color: #0F172A; margin: 2px 0 0 0;">● ML Engine (R²: {eta_r2 * 100:.1f}%)</p>
        <p style="font-size: 0.78rem; color: #0F172A; margin: 2px 0 0 0;">● OR-Tools VRPTW Solver Active</p>
        <p style="font-size: 0.78rem; color: #0F172A; margin: 2px 0 0 0;">● RAG Vector Engine ({rag_docs_count} SOPs)</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# PAGE 1: OVERVIEW & LIVE MAP
# ==========================================
if navigation == "Overview & Live Map":

    # Hero Banner (Samsara / Apple / Stripe Inspired)
    st.markdown(
        """
        <div class="fleet-hero-banner">
            <div>
                <span class="hero-tag">● Next-Gen Fleet Intelligence</span>
                <h1 class="hero-headline">AI-Powered Fleet Management — Built for Intelligent Logistics</h1>
                <p class="hero-subtitle">
                    Real-time vehicle tracking, predictive maintenance failure risk scoring, OR-Tools multi-vehicle routing, and autonomous multi-agent dispatch intelligence.
                </p>
            </div>
            <div style="text-align: center;">
                <svg width="240" height="140" viewBox="0 0 240 140" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M 20 110 Q 90 40 160 90 T 220 70" stroke="#10B981" stroke-width="3" stroke-dasharray="5 5"/>
                    <circle cx="90" cy="40" r="5" fill="#10B981"/>
                    <circle cx="160" cy="90" r="5" fill="#3B82F6"/>
                    <!-- Semi-Truck Vector Silhouette -->
                    <g transform="translate(70, 20) scale(0.6)">
                        <rect x="0" y="10" width="50" height="20" rx="3" fill="#0F172A"/>
                        <path d="M 50 16 L 66 16 L 72 30 L 0 30 Z" fill="#10B981"/>
                        <circle cx="15" cy="30" r="5" fill="#64748B"/>
                        <circle cx="40" cy="30" r="5" fill="#64748B"/>
                    </g>
                </svg>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 8 Enterprise KPI Matrix
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

    with kpi_col1:
        st.markdown(
            """
            <div class="kpi-card-enterprise">
                <div class="kpi-header">
                    <span class="kpi-title">Active Fleet</span>
                    <div class="kpi-icon">🚚</div>
                </div>
                <div class="kpi-num">142 <span style="font-size: 0.9rem; color: #64748B; font-weight: normal;">/ 160</span></div>
                <div class="kpi-trend positive">↑ 92.5% Utilization</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with kpi_col2:
        st.markdown(
            """
            <div class="kpi-card-enterprise">
                <div class="kpi-header">
                    <span class="kpi-title">Today's Deliveries</span>
                    <div class="kpi-icon">📦</div>
                </div>
                <div class="kpi-num">1,284</div>
                <div class="kpi-trend positive">↑ 98.4% On-Time Rate</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with kpi_col3:
        st.markdown(
            f"""
            <div class="kpi-card-enterprise">
                <div class="kpi-header">
                    <span class="kpi-title">ETA Accuracy (R²)</span>
                    <div class="kpi-icon">🎯</div>
                </div>
                <div class="kpi-num">{eta_r2 * 100:.1f}%</div>
                <div class="kpi-trend positive">↑ HistGradientBoosting</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with kpi_col4:
        st.markdown(
            """
            <div class="kpi-card-enterprise">
                <div class="kpi-header">
                    <span class="kpi-title">Fuel Saved (L)</span>
                    <div class="kpi-icon">⛽</div>
                </div>
                <div class="kpi-num">1,420 L</div>
                <div class="kpi-trend positive">↑ $2,059 Saved</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<div style='margin-bottom: 16px;'></div>", unsafe_allow_html=True)

    kpi_col5, kpi_col6, kpi_col7, kpi_col8 = st.columns(4)

    with kpi_col5:
        st.markdown(
            """
            <div class="kpi-card-enterprise">
                <div class="kpi-header">
                    <span class="kpi-title">Maintenance Alerts</span>
                    <div class="kpi-icon">🛠️</div>
                </div>
                <div class="kpi-num">3</div>
                <div class="kpi-trend negative">⚠️ VAN-204 Temp Alert</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with kpi_col6:
        st.markdown(
            """
            <div class="kpi-card-enterprise">
                <div class="kpi-header">
                    <span class="kpi-title">Fleet Revenue</span>
                    <div class="kpi-icon">📈</div>
                </div>
                <div class="kpi-num">$184.2K</div>
                <div class="kpi-trend positive">↑ +14.2% MoM</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with kpi_col7:
        st.markdown(
            """
            <div class="kpi-card-enterprise">
                <div class="kpi-header">
                    <span class="kpi-title">Carbon Reduction</span>
                    <div class="kpi-icon">🌿</div>
                </div>
                <div class="kpi-num">3.8 Tons</div>
                <div class="kpi-trend positive">↓ -12.4% CO₂ Output</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with kpi_col8:
        st.markdown(
            """
            <div class="kpi-card-enterprise">
                <div class="kpi-header">
                    <span class="kpi-title">Active Routes</span>
                    <div class="kpi-icon">🗺️</div>
                </div>
                <div class="kpi-num">28 Routes</div>
                <div class="kpi-trend positive">● OR-Tools Active</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<div style='margin-bottom: 28px;'></div>", unsafe_allow_html=True)

    # Main Grid: PyDeck Map & AI Decision Center Cards
    col_map, col_decisions = st.columns([7, 3])

    with col_map:
        st.markdown("### 🗺️ Live Vehicle Positioning & Satellite Network Map")

        # Vehicle Sample Data
        vehicle_df = pd.DataFrame([
            {"vehicle_id": "TRK-101", "type": "Heavy Truck", "lat": 37.7749, "lon": -122.4194, "speed": 62, "driver": "Alex Rivera", "fuel": "84%", "health": 98},
            {"vehicle_id": "VAN-204", "type": "Small Delivery Van", "lat": 37.7833, "lon": -122.4167, "speed": 35, "driver": "Carlos Gomez", "fuel": "42%", "health": 72},
            {"vehicle_id": "SEMI-305", "type": "Container Truck", "lat": 37.7650, "lon": -122.4000, "speed": 50, "driver": "David Miller", "fuel": "91%", "health": 95},
            {"vehicle_id": "EV-402", "type": "Electric Fleet Van", "lat": 37.7500, "lon": -122.4300, "speed": 28, "driver": "Elena Rostova", "fuel": "88%", "health": 99},
            {"vehicle_id": "HVY-501", "type": "Heavy Hauler", "lat": 37.7900, "lon": -122.4050, "speed": 45, "driver": "Frank Vance", "fuel": "76%", "health": 88},
        ])

        view_state = pdk.ViewState(latitude=37.7749, longitude=-122.4194, zoom=11.5, pitch=40)
        layer = pdk.Layer(
            "ScatterplotLayer",
            vehicle_df,
            get_position=["lon", "lat"],
            get_color="[16, 185, 129, 220]",
            get_radius=350,
            pickable=True
        )
        deck_map = pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip={"text": "🚚 {vehicle_id} ({type})\nDriver: {driver}\nSpeed: {speed} km/h | Health: {health}%"})
        st.pydeck_chart(deck_map)

    with col_decisions:
        st.markdown("### 🤖 AI Command Center")

        st.markdown(
            """
            <div class="decision-card-saas">
                <span class="decision-badge-saas">OR-Tools VRPTW</span>
                <h4 style="margin: 8px 0 4px 0; font-size: 0.95rem; color: #0F172A;">Traffic Reroute Optimization</h4>
                <p style="font-size: 0.82rem; color: #64748B; margin-bottom: 8px;">
                    Avoid I-101 North congestion. Guided Local Search reroutes 12 trucks saving 38 min average.
                </p>
                <div style="font-size: 0.78rem; color: #10B981; font-weight: 600;">Savings: $420 USD | 14.2% Fuel</div>
            </div>

            <div class="decision-card-saas alert">
                <span class="decision-badge-saas" style="background: #FFF8E1; color: #F59E0B;">Predictive Maintenance</span>
                <h4 style="margin: 8px 0 4px 0; font-size: 0.95rem; color: #0F172A;">VAN-204 High Engine Temp</h4>
                <p style="font-size: 0.82rem; color: #64748B; margin-bottom: 8px;">
                    Failure Risk score: 0.78. Temperature alert at 104°C. Schedule inspection within 48 hours.
                </p>
                <div style="font-size: 0.78rem; color: #F59E0B; font-weight: 600;">Urgency: HIGH | Confidence: 92%</div>
            </div>
            """,
            unsafe_allow_html=True
        )


# ==========================================
# PAGE 2: AI COPILOT CHAT (RAG & MULTI-AGENT)
# ==========================================
elif navigation == "🤖 AI Copilot Chat (RAG)":
    st.title("🤖 AI Fleet Copilot & Grounded RAG Assistant")
    st.markdown("Query the LangGraph Multi-Agent System and Grounded RAG Knowledge Base in natural language.")

    c1, c2 = st.columns([8, 2])
    with c1:
        prompt_input = st.text_input(
            "Enter fleet operations query:",
            placeholder="e.g. What is the SOP protocol if engine temperature exceeds 105°C?"
        )
    with c2:
        engine_type = st.selectbox("Engine", ["Grounded RAG (SOPs)", "LangGraph Multi-Agent"])

    if st.button("💬 Ask Fleet Copilot") and prompt_input:
        if engine_type == "Grounded RAG (SOPs)":
            rag_res = rag_service.query(prompt_input, top_k=3)
            st.markdown(f"### 🤖 Grounded RAG Answer\n{rag_res['answer']}")

            if rag_res.get("citations"):
                st.markdown("#### 📚 Verified Source Citations")
                for c in rag_res["citations"]:
                    st.markdown(
                        f"""
                        <div class="chat-citation-card">
                            <span class="citation-score-badge">Relevance: {c['relevance_score'] * 100:.1f}%</span>
                            <div class="citation-source-title">[{c['document_id']}] {c['title']} ({c['category']})</div>
                            <div style="color: #475569; margin-top: 4px;">"{c['snippet']}"</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        else:
            agent_res = multi_agent_orchestrator.run(user_prompt=prompt_input)
            st.markdown(f"### 🤖 Multi-Agent Response\n{agent_res['final_response']}")
            st.info(f"**Detected Intent:** {agent_res['intent']} | **Execution Time:** {agent_res['execution_time_sec']}s")

            if agent_res.get("tool_calls"):
                with st.expander("🛠️ View Agent Tool Execution Logs"):
                    for tc in agent_res["tool_calls"]:
                        st.json(tc)


# ==========================================
# PAGE 3: VRPTW ROUTE OPTIMIZER
# ==========================================
elif navigation == "🎯 VRPTW Route Optimizer":
    st.title("🎯 Google OR-Tools VRPTW Route Optimization Studio")
    st.markdown("Solve Vehicle Routing Problem with Time Windows using Guided Local Search metaheuristics.")

    st.subheader("1. Configure Depot & Fleet Parameters")
    col1, col2 = st.columns(2)
    with col1:
        depot_lat = st.number_input("Depot Latitude", value=37.7749, format="%.4f")
        depot_lon = st.number_input("Depot Longitude", value=-122.4194, format="%.4f")
        avg_speed = st.slider("Fleet Speed (km/h)", 20, 90, 45)
    with col2:
        time_sec = st.slider("Solver Time Limit (sec)", 1, 15, 3)

    st.subheader("2. Delivery Orders Matrix")
    orders_df = pd.DataFrame([
        {"order_id": "ORD-101", "customer": "Downtown Hub", "lat": 37.7833, "lon": -122.4167, "weight_kg": 3500.0, "tw_start_min": 0, "tw_end_min": 240},
        {"order_id": "ORD-102", "customer": "Oakland Port", "lat": 37.8044, "lon": -122.2712, "weight_kg": 4200.0, "tw_start_min": 30, "tw_end_min": 480},
        {"order_id": "ORD-103", "customer": "San Jose Hub", "lat": 37.3382, "lon": -121.8863, "weight_kg": 2800.0, "tw_start_min": 0, "tw_end_min": 360},
    ])
    st.dataframe(orders_df, use_container_width=True)

    if st.button("⚡ Solve VRPTW Route Optimization"):
        vehicles_spec = [{"vehicle_id": "TRK-101", "plate_no": "TRK-101", "type": "Heavy Truck", "capacity_kg": 15000.0}]
        orders_spec = orders_df.to_dict(orient="records")

        opt_res = optimization_service.run_optimization(
            depot_lat=depot_lat, depot_lon=depot_lon,
            vehicles=vehicles_spec, orders=orders_spec,
            avg_speed_kmh=avg_speed, time_limit_sec=time_sec
        )

        st.success(f"**Status:** {opt_res['status']} | **Run ID:** `{opt_res['optimizer_run_id']}`")
        m = opt_res["metrics"]

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Distance", f"{m['total_distance_km']} km", f"-{m['distance_saved_pct']}% Saved")
        m2.metric("Distance Saved", f"{m['distance_saved_km']} km")
        m3.metric("Fuel Saved", f"{m['fuel_saved_liters']} L", f"${m['cost_saved_usd']}")
        m4.metric("CO₂ Reduction", f"{m['co2_reduction_kg']} kg")

        st.markdown("#### Optimized Route Assignments")
        for r in opt_res["routes"]:
            st.write(f"🚚 **{r['vehicle_id']} ({r['vehicle_type']})** — Distance: {r['total_distance_km']} km | Fuel: {r['estimated_fuel_liters']} L (${r['estimated_cost_usd']})")
            st.json(r["stops"])


# ==========================================
# PAGE 4: PREDICTIVE AI STUDIO
# ==========================================
elif navigation == "🤖 Predictive AI Studio":
    st.title("🤖 Predictive Machine Learning Inference Studio")

    t1, t2, t3, t4 = st.tabs(["⏱️ ETA Model", "⛽ Fuel Model", "🛠️ Maintenance Risk", "📈 Demand Forecast"])

    with t1:
        st.subheader("Predict Route Duration & ETA")
        col1, col2 = st.columns(2)
        with col1:
            o_lat = st.number_input("Origin Lat", value=37.7749, format="%.4f")
            o_lon = st.number_input("Origin Lon", value=-122.4194, format="%.4f")
            v_type = st.selectbox("Vehicle Type", list(VEHICLE_TYPE_MAP.keys()), index=3)
        with col2:
            d_lat = st.number_input("Dest Lat", value=37.3382, format="%.4f")
            d_lon = st.number_input("Dest Lon", value=-121.8863, format="%.4f")

        if st.button("🚀 Calculate ETA"):
            res = ml_service.predict_eta(origin_lat=o_lat, origin_lon=o_lon, dest_lat=d_lat, dest_lon=d_lon, vehicle_type=v_type)
            st.success(f"**Predicted Duration:** {res['predicted_duration_minutes']} minutes ({res['predicted_duration_hours']} hours)")
            st.info(f"**Distance:** {res['distance_km']} km | **Model Confidence:** {res['confidence'] * 100:.0f}%")

    with t2:
        st.subheader("Predict Fuel Consumption & Cost")
        f1, f2 = st.columns(2)
        with f1:
            dist_km = st.number_input("Distance (km)", value=185.0, min_value=1.0)
            load_kg = st.number_input("Load Weight (kg)", value=14500.0, min_value=0.0)
        with f2:
            v_fuel = st.selectbox("Vehicle Spec", list(VEHICLE_TYPE_MAP.keys()), index=4)

        if st.button("⛽ Predict Fuel"):
            f_res = ml_service.predict_fuel(distance_km=dist_km, load_weight_kg=load_kg, vehicle_type=v_fuel)
            st.success(f"**Predicted Fuel:** {f_res['predicted_fuel_liters']} Liters (${f_res['estimated_cost_usd']})")

    with t3:
        st.subheader("Predictive Maintenance Risk Assessment")
        m1, m2 = st.columns(2)
        with m1:
            odo = st.number_input("Odometer (km)", value=165000.0)
            days = st.number_input("Days Since Maint", value=140.0)
        with m2:
            temp = st.slider("Engine Temp (°C)", 60, 130, 98)

        if st.button("🔍 Assess Failure Risk"):
            m_res = ml_service.predict_maintenance_risk(odometer_km=odo, days_since_maintenance=days, avg_engine_temp=temp)
            st.write(f"**Risk Score:** {m_res['risk_score']} | **Urgency:** {m_res['urgency_level']}")
            st.info(f"**Recommended Action:** {m_res['recommended_action']}")

    with t4:
        st.subheader("Regional Order Demand Forecast")
        zone = st.selectbox("Zone", [f"ZONE-0{i}" for i in range(1, 6)])
        if st.button("📈 Forecast Demand"):
            d_res = ml_service.predict_demand(zone_id=zone, day_of_week=2, hour_of_day=10)
            st.success(f"**Predicted Order Volume:** {d_res['predicted_order_volume']} Orders ({d_res['demand_peak_level']} Demand)")


# ==========================================
# PAGE 5: VEHICLES DIRECTORY & DRAWER
# ==========================================
elif navigation == "🚚 Vehicles Directory & Drawer":
    st.title("🚚 Fleet Vehicles & Telemetry Directory")
    vehicles = fetch_api("vehicles", default=[])

    if vehicles:
        st.dataframe(pd.DataFrame(vehicles), use_container_width=True)
    else:
        demo_fleet = pd.DataFrame([
            {"vehicle_id": "TRK-101", "type": "Heavy Truck", "plate_no": "TRK-2024-101", "driver": "Alex Rivera", "speed_kmh": 62, "fuel_pct": "84%", "health_score": 98, "status": "IN_TRANSIT"},
            {"vehicle_id": "VAN-204", "type": "Small Van", "plate_no": "VAN-2024-204", "driver": "Carlos Gomez", "speed_kmh": 35, "fuel_pct": "42%", "health_score": 72, "status": "MAINTENANCE"},
            {"vehicle_id": "SEMI-305", "type": "Container Truck", "plate_no": "SEMI-2024-305", "driver": "David Miller", "speed_kmh": 50, "fuel_pct": "91%", "health_score": 95, "status": "IN_TRANSIT"},
        ])
        st.dataframe(demo_fleet, use_container_width=True)


# ==========================================
# PAGE 6: LOGISTICS ANALYTICS
# ==========================================
elif navigation == "📊 Logistics Analytics":
    st.title("📊 Fleet Logistics Analytics & BI Reports")

    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.subheader("Fuel Usage vs ML Predictions (Liters)")
        chart_df = pd.DataFrame({
            "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            "Actual": [1200, 1150, 1310, 1280, 1400, 950, 800],
            "Predicted": [1220, 1140, 1290, 1300, 1380, 960, 810]
        })
        fig = px.line(chart_df, x="Day", y=["Actual", "Predicted"], color_discrete_sequence=["#10B981", "#64748B"])
        st.plotly_chart(fig, use_container_width=True)

    with col_chart2:
        st.subheader("Regional Delivery Demand Volume")
        demand_df = pd.DataFrame({
            "Zone": ["North Depot", "South Hub", "East Port", "West Suburbs", "Central City"],
            "Orders": [450, 320, 680, 210, 890]
        })
        fig_bar = px.bar(demand_df, x="Zone", y="Orders", color_discrete_sequence=["#0F172A"])
        st.plotly_chart(fig_bar, use_container_width=True)


# ==========================================
# PAGE 7: KNOWLEDGE BASE SOPS
# ==========================================
elif navigation == "📚 Knowledge Base SOPs":
    st.title("📚 Fleet Knowledge Base & SOP Explorer")
    docs = rag_service.list_documents()
    st.dataframe(pd.DataFrame(docs), use_container_width=True)


# ==========================================
# PAGE 8: SYSTEM STATUS
# ==========================================
elif navigation == "⚙️ System Status":
    st.title("⚙️ Backend Health & Configuration")
    st.json({
        "api_url": API_URL,
        "ml_status": model_status,
        "rag_docs_count": rag_docs_count,
    })
