# 🚚 AI-Powered Fleet Management & Smart Logistics Platform

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-2F6B45.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL / PostGIS](https://img.shields.io/badge/PostgreSQL-15%20%2B%20PostGIS-336791.svg)](https://postgis.net/)
[![Google OR-Tools](https://img.shields.io/badge/Google%20OR--Tools-VRPTW%209.15-4285F4.svg)](https://developers.google.com/optimization)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-FF6F00.svg)](https://github.com/langchain-ai/langgraph)
[![Build & Test Status](https://img.shields.io/badge/Pytest-32%2F32%20Passed-success.svg)](#-test-suite--verification)

A production-grade, enterprise SaaS platform engineered for real-time fleet operations, predictive ML telemetry analysis, constraint-based Vehicle Routing Problem with Time Windows (VRPTW) optimization, multi-agent LLM orchestration, and grounded Retrieval-Augmented Generation (RAG) knowledge retrieval.

---

## 🏛️ Platform Architecture

```
                                  +---------------------------------------+
                                  |   Streamlit SaaS Operations Dashboard |
                                  |   (Port 8501: PyDeck, Plotly, Chat UI)|
                                  +-------------------+-------------------+
                                                      |
                                                      v
                                  +-------------------+-------------------+
                                  |    FastAPI REST API Gateway (/api/v1) |
                                  |    (Async Engine, JWT Auth, OpenAPI)  |
                                  +---------+-----------------+-----------+
                                            |                 |
      +-------------------------------------+                 +-------------------------------------+
      |                                     |                                                       |
      v                                     v                                                       v
+-----+-------------------+   +-------------+-------------------+                     +-------------+-------------------+
|  ML Prediction Engine   |   | Google OR-Tools VRPTW Engine   |                     | LangGraph Multi-Agent Engine     |
| (GradientBoosting models|   | (Multi-Capacity, Time Windows,    |                     | (Router, Dispatch, Maintenance,   |
|  ETA, Fuel, Risk, Demand) |   |  Guided Local Search Metaheuristics)|                   |  Optimizer & Synthesizer Agents) |
+-------------------------+   +---------------------------------+                     +-------------+-------------------+
                                                                                                    |
                                                                                                    v
                                                                                      +-------------+-------------------+
                                                                                      | Grounded RAG Vector Engine        |
                                                                                      | (TF-IDF Index, SOP Retrieval,    |
                                                                                      |  Relevance Source Citations)     |
                                                                                      +---------------------------------+
```

---

## 🚀 Completed Implementation Phases

1. **Phase 1: Project Scaffolding & Configuration**
   - Configured FastAPI async backend engine, environment settings with Pydantic BaseSettings, and structured logging.
2. **Phase 2: Database Design & PostGIS Schema**
   - Engineered SQLAlchemy 2.0 async ORM models (`User`, `Vehicle`, `Driver`, `Order`, `Route`, `Telemetry`, `MaintenanceLog`, `Prediction`, `AgentRun`) with PostGIS spatial geometry indexing.
3. **Phase 3: Security & Role-Based Access Control (RBAC)**
   - Implemented OAuth2 Password Bearer flow, JWT authentication, bcrypt password hashing, and granular role enforcement (`ADMIN`, `FLEET_MANAGER`, `DISPATCHER`, `DRIVER`).
4. **Phase 4: Core Domain REST API Services**
   - Built full CRUD endpoints for Vehicles, Drivers, Orders, Routes, Telemetry Ingestion, and Maintenance Logs with unit/integration test coverage.
5. **Phase 5: Machine Learning Suite & Inference Engine**
   - Synthetic dataset generator & model training pipeline (`HistGradientBoostingRegressor`, `RandomForestRegressor`) saving `.joblib` model artifacts and metadata for:
     - ⏱️ **Route Duration & ETA Prediction**
     - ⛽ **Fuel Consumption & Cost Estimation**
     - 🛠️ **Predictive Maintenance & Failure Risk Assessment**
     - 📈 **Regional Delivery Demand Forecasting**
6. **Phase 6: Google OR-Tools VRPTW Route Optimization Engine**
   - Solves Vehicle Routing Problem with Time Windows (VRPTW) enforcing payload capacity constraints (`capacity_kg`), customer time windows (`tw_start_min`, `tw_end_min`), and Guided Local Search metaheuristics. Automatically persists optimized routes into PostgreSQL.
7. **Phase 7: LangGraph Multi-Agent Orchestration System**
   - Autonomous multi-agent graph system featuring:
     - **Router Agent**: Intent classification (`DISPATCH`, `MAINTENANCE`, `OPTIMIZATION`, `FLEET_STATUS`, `GENERAL_QA`).
     - **Dispatch Specialist Agent**: Calculates route ETA & fuel usage.
     - **Maintenance Specialist Agent**: Evaluates vehicle health and breakdown urgency.
     - **Optimizer Specialist Agent**: Invokes OR-Tools VRPTW route solver.
     - **Synthesizer Agent**: Aggregates specialist reasoning and tool execution logs into clear responses.
8. **Phase 8: Grounded Retrieval-Augmented Generation (RAG) System**
   - TF-IDF semantic vector store & SOP knowledge base loader indexing operational procedures (Cold Chain Controls, Engine Overheating Protocols, ELD Compliance, Hazmat Transit, Fuel Conservation). Returns grounded answers with source citations.
9. **Phase 9: Enterprise SaaS Dashboard & Live Operations Hub**
   - Streamlit operations dashboard featuring PyDeck 3D live vehicle tracking, AI Copilot chat interface, VRPTW interactive solver studio, ML prediction tools, and Plotly analytics.
10. **Phase 10: Docker Compose Production Deployment & Verification**
    - Multi-container orchestration (`postgres`, `redis`, `api`, `celery_worker`, `dashboard`) with 100% passing test suite (**32/32 tests passed**).

---

## ⚡ Quickstart Guide

### Option 1: Docker Compose Deployment (Recommended)

To spin up the entire platform (PostgreSQL, Redis, FastAPI Backend, Celery Worker, and Streamlit Dashboard) with a single command:

```bash
# Clone Repository
git clone https://github.com/shubham-gaikwad44/AI-Powered-Fleet-Management-Smart-Logistics-Platform.git
cd "AI-Powered Fleet Management & Smart Logistics Platform"

# Build and Start Containers
docker-compose up --build -d
```

- **FastAPI Interactive Swagger Docs**: `http://localhost:8000/docs`
- **Streamlit Operations Dashboard**: `http://localhost:8501`

---

### Option 2: Local Python Virtual Environment

```bash
# Initialize Virtual Environment
python -m venv .venv
.venv\Scripts\activate  # Windows (or source .venv/bin/activate on Linux/macOS)

# Install Dependencies
pip install -r requirements.txt

# Run FastAPI Backend
uvicorn api.main:app --reload --port 8000

# Run Streamlit Operations Dashboard (in a second terminal)
streamlit run dashboard/app.py --server.port=8501
```

---

## 🧪 Test Suite & Verification

Execute the complete automated test suite using `pytest`:

```bash
.venv\Scripts\python -m pytest -v
```

### Passing Test Output (32/32 Passed)
```text
============================= test session starts =============================
platform win32 -- Python 3.13.3, pytest-9.1.1, pluggy-1.6.0
rootdir: D:\Final_Year_project\AI-Powered Fleet Management & Smart Logistics Platform

tests\test_agents.py ...                                                 [  9%]
tests\test_auth.py ....                                                  [ 21%]
tests\test_database.py .....                                             [ 37%]
tests\test_drivers.py .                                                  [ 40%]
tests\test_health.py ...                                                 [ 50%]
tests\test_maintenance.py .                                              [ 53%]
tests\test_ml.py ....                                                    [ 65%]
tests\test_optimization.py ...                                           [ 75%]
tests\test_orders.py .                                                   [ 78%]
tests\test_rag.py ...                                                    [ 87%]
tests\test_routes.py .                                                   [ 90%]
tests\test_telemetry.py .                                                [ 93%]
tests\test_vehicles.py ..                                                [100%]

===================== 32 passed in 27.12s ======================
```

---

## 📄 License & Attribution

Developed for Final Year Engineering Capstone Project. Open source under the MIT License.
