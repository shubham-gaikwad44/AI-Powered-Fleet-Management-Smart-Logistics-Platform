import pytest
from httpx import AsyncClient

from agents.tools import (
    get_fleet_status_tool,
    predict_eta_tool,
    predict_fuel_tool,
    predict_maintenance_risk_tool,
)
from agents.orchestrator import multi_agent_orchestrator


def test_agent_tools_execution():
    fleet = get_fleet_status_tool()
    assert "active_vehicles" in fleet
    assert fleet["system_health"] == "Operational"

    eta = predict_eta_tool(37.7749, -122.4194, 37.3382, -121.8863)
    assert eta["predicted_duration_minutes"] > 0

    fuel = predict_fuel_tool(120.0, 8000.0)
    assert fuel["predicted_fuel_liters"] > 0

    maint = predict_maintenance_risk_tool(150000.0, 90.0)
    assert 0.0 <= maint["risk_score"] <= 1.0


def test_multi_agent_orchestrator_routing():
    # 1. Dispatch Intent
    res_dispatch = multi_agent_orchestrator.run("What is the travel time and ETA for Heavy Truck from SF to San Jose?")
    assert res_dispatch["intent"] == "DISPATCH"
    assert "Dispatch Recommendation" in res_dispatch["final_response"]
    assert len(res_dispatch["tool_calls"]) >= 2

    # 2. Maintenance Intent
    res_maint = multi_agent_orchestrator.run("Check engine temp and breakdown health risk for truck with 190000 km")
    assert res_maint["intent"] == "MAINTENANCE"
    assert "Predictive Maintenance" in res_maint["final_response"]

    # 3. Optimization Intent
    res_opt = multi_agent_orchestrator.run("Optimize delivery routes for 2 container trucks and 5 orders")
    assert res_opt["intent"] == "OPTIMIZATION"
    assert "VRPTW Route Optimization" in res_opt["final_response"]

    # 4. Fleet Status Intent
    res_status = multi_agent_orchestrator.run("How many active vehicles are currently operating in the fleet?")
    assert res_status["intent"] == "FLEET_STATUS"
    assert "Live Fleet Operations Status" in res_status["final_response"]


@pytest.mark.asyncio
async def test_agent_api_endpoints_and_db(async_client: AsyncClient, dispatcher_headers: dict):
    # 1. Execute Agent Workflow Endpoint
    exec_payload = {
        "prompt": "Calculate ETA and fuel consumption for Heavy Truck from San Francisco to Oakland.",
        "session_id": "test-session-777",
        "context": {
            "origin_lat": 37.7749,
            "origin_lon": -122.4194,
            "dest_lat": 37.8044,
            "dest_lon": -122.2712,
            "vehicle_type": "Heavy Truck",
            "load_weight_kg": 9500.0
        }
    }

    exec_res = await async_client.post("/api/v1/agents/execute", json=exec_payload, headers=dispatcher_headers)
    assert exec_res.status_code == 200
    exec_data = exec_res.json()
    assert exec_data["session_id"] == "test-session-777"
    assert exec_data["intent"] == "DISPATCH"
    assert "final_response" in exec_data
    run_id = exec_data["run_id"]

    # 2. List Stored Agent Runs
    runs_res = await async_client.get("/api/v1/agents/runs?session_id=test-session-777", headers=dispatcher_headers)
    assert runs_res.status_code == 200
    runs = runs_res.json()
    assert len(runs) >= 1
    assert runs[0]["input_text"] == exec_payload["prompt"]

    # 3. Fetch Agent Run Detail by ID
    run_detail_res = await async_client.get(f"/api/v1/agents/runs/{run_id}", headers=dispatcher_headers)
    assert run_detail_res.status_code == 200
    assert run_detail_res.json()["id"] == run_id
