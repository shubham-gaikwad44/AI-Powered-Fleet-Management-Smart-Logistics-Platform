import pytest
from httpx import AsyncClient

from ml.data_generator import (
    generate_eta_dataset,
    generate_fuel_dataset,
    generate_maintenance_dataset,
    generate_demand_dataset,
)
from ml.service import ml_service


def test_ml_data_generator():
    df_eta = generate_eta_dataset(n_samples=50)
    assert len(df_eta) == 50
    assert "duration_minutes" in df_eta.columns

    df_fuel = generate_fuel_dataset(n_samples=50)
    assert len(df_fuel) == 50
    assert "fuel_liters" in df_fuel.columns

    df_maint = generate_maintenance_dataset(n_samples=50)
    assert len(df_maint) == 50
    assert "risk_score" in df_maint.columns

    df_demand = generate_demand_dataset(n_samples=50)
    assert len(df_demand) == 50
    assert "demand_volume" in df_demand.columns


def test_ml_service_direct_inference():
    # 1. ETA
    eta_res = ml_service.predict_eta(
        origin_lat=37.7749,
        origin_lon=-122.4194,
        dest_lat=37.3382,
        dest_lon=-121.8863,
        vehicle_type="Heavy Truck"
    )
    assert eta_res["distance_km"] > 0
    assert eta_res["predicted_duration_minutes"] > 0
    assert 0.0 <= eta_res["confidence"] <= 1.0

    # 2. Fuel
    fuel_res = ml_service.predict_fuel(
        distance_km=150.0,
        load_weight_kg=10000.0,
        vehicle_type="Heavy Truck"
    )
    assert fuel_res["predicted_fuel_liters"] > 0
    assert fuel_res["estimated_cost_usd"] > 0

    # 3. Maintenance Risk
    maint_res = ml_service.predict_maintenance_risk(
        odometer_km=180000.0,
        days_since_maintenance=150.0,
        avg_engine_temp=98.0
    )
    assert 0.0 <= maint_res["risk_score"] <= 1.0
    assert maint_res["urgency_level"] in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

    # 4. Demand
    demand_res = ml_service.predict_demand(
        zone_id="ZONE-02",
        day_of_week=1,
        hour_of_day=9
    )
    assert demand_res["predicted_order_volume"] >= 1
    assert demand_res["demand_peak_level"] in ["LOW", "MODERATE", "HIGH", "VERY HIGH"]


@pytest.mark.asyncio
async def test_ml_api_endpoints_and_persistence(async_client: AsyncClient, dispatcher_headers: dict):
    # 1. Predict ETA Endpoint
    eta_req = {
        "origin_lat": 37.7749,
        "origin_lon": -122.4194,
        "dest_lat": 37.3382,
        "dest_lon": -121.8863,
        "vehicle_type": "Heavy Truck",
        "entity_id": "test-route-888"
    }
    eta_res = await async_client.post("/api/v1/ml/predict/eta", json=eta_req, headers=dispatcher_headers)
    assert eta_res.status_code == 200
    eta_data = eta_res.json()
    assert "predicted_duration_minutes" in eta_data
    assert "prediction_id" in eta_data

    # 2. Predict Fuel Endpoint
    fuel_req = {
        "distance_km": 120.5,
        "load_weight_kg": 8500.0,
        "vehicle_type": "Container Truck",
        "entity_id": "test-veh-999"
    }
    fuel_res = await async_client.post("/api/v1/ml/predict/fuel", json=fuel_req, headers=dispatcher_headers)
    assert fuel_res.status_code == 200
    fuel_data = fuel_res.json()
    assert "predicted_fuel_liters" in fuel_data
    assert "prediction_id" in fuel_data

    # 3. Predict Maintenance Endpoint
    maint_req = {
        "odometer_km": 210000.0,
        "days_since_maintenance": 180.0,
        "avg_engine_temp": 102.5,
        "vehicle_id": "test-veh-999"
    }
    maint_res = await async_client.post("/api/v1/ml/predict/maintenance", json=maint_req, headers=dispatcher_headers)
    assert maint_res.status_code == 200
    maint_data = maint_res.json()
    assert "risk_score" in maint_data
    assert "urgency_level" in maint_data

    # 4. Predict Demand Endpoint
    demand_req = {
        "zone_id": "ZONE-05",
        "day_of_week": 2,
        "hour_of_day": 10
    }
    demand_res = await async_client.post("/api/v1/ml/predict/demand", json=demand_req, headers=dispatcher_headers)
    assert demand_res.status_code == 200
    demand_data = demand_res.json()
    assert "predicted_order_volume" in demand_data

    # 5. List Stored Prediction Audit Logs
    list_res = await async_client.get("/api/v1/ml/predictions", headers=dispatcher_headers)
    assert list_res.status_code == 200
    records = list_res.json()
    assert len(records) >= 4

    # 6. Check Model Status Endpoint
    status_res = await async_client.get("/api/v1/ml/models/status", headers=dispatcher_headers)
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert "models" in status_data
    assert "eta" in status_data["models"]


@pytest.mark.asyncio
async def test_ml_retrain_endpoint(async_client: AsyncClient, admin_headers: dict):
    retrain_res = await async_client.post("/api/v1/ml/retrain", headers=admin_headers)
    assert retrain_res.status_code == 200
    res_data = retrain_res.json()
    assert res_data["status"] == "success"
    assert "metadata" in res_data
