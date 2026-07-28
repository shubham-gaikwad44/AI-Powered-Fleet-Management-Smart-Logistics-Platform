# AI-Powered Fleet Management & Smart Logistics Platform

[![CI Pipeline](https://github.com/your-org/fleet-ai-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/fleet-ai-platform/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://www.docker.com/)

An end-to-end production-grade AI platform combining **Gradient-Boosted Machine Learning models** (ETA, Fuel, Demand, Predictive Maintenance), **Google OR-Tools Vehicle Routing Optimization (VRPTW)**, **LangGraph Multi-Agent Orchestration**, and a **Grounded RAG Assistant** with an **Enterprise SaaS Dashboard**.

---

## 🏗️ Architecture Overview

```mermaid
flowchart TB
    U[Ops Manager / User] --> DASH[Streamlit Operations Dashboard]
    DASH --> API[FastAPI Modular Monolith]
    API --> DB[(PostgreSQL + PostGIS)]
    API --> CACHE[(Redis)]
    API --> CELERY[Celery Workers]
    CELERY --> OPT[Optimization Engine\nOR-Tools + NetworkX + OSMnx]
    API --> MLSVC[ML Prediction Service]
    MLSVC --> MLFLOW[(MLflow Model Registry)]
    API --> AGENTS[LangGraph Multi-Agent System]
    AGENTS --> OPT
    AGENTS --> MLSVC
    AGENTS --> RAG[RAG Pipeline]
    RAG --> VDB[(Vector DB - Chroma)]
```

---

## 🚀 Phase 1 Deliverables & Features

- **Modular Monolith Foundation**: Clean architecture separating `api/`, `db/`, `ml/`, `optimization/`, `agents/`, `rag/`, `dashboard/`, and `tests/`.
- **PostgreSQL + PostGIS**: Containerized spatial database supporting real-world vehicle tracking and distance queries.
- **Redis & Celery Async Backbone**: High-speed caching for hot telemetry and asynchronous background job queuing.
- **FastAPI Async Engine**: Pydantic v2 schemas, structured `structlog` logging, CORS middleware, and automated OpenAPI documentation (`/docs`).
- **Enterprise SaaS Design System**: Streamlit Operations Dashboard implementing a Swiss/Apple-inspired UI (#F8F9FA background, #2F6B45 primary green, glass sidebar, KPI cards, interactive PyDeck fleet map).
- **CI/CD Integration**: GitHub Actions automated linting (`ruff`) and test suite execution (`pytest`).

---

## 💻 Quickstart Guide (Local Development)

### Option 1: Running with Docker Compose (Recommended)

Bring up the complete stack (PostgreSQL + PostGIS, Redis, FastAPI, Celery Worker, Streamlit Dashboard) with a single command:

```bash
docker-compose up --build -d
```

Access services:
- **FastAPI Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Check Endpoint**: [http://localhost:8000/health](http://localhost:8000/health)
- **Operations Dashboard**: [http://localhost:8501](http://localhost:8501)

### Option 2: Local Python Setup

1. **Clone & Virtualenv Setup**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run FastAPI Backend**:
   ```bash
   uvicorn api.main:app --reload --port 8000
   ```

3. **Run Streamlit Dashboard**:
   ```bash
   streamlit run dashboard/app.py
   ```

4. **Run Test Suite**:
   ```bash
   pytest -v
   ```
