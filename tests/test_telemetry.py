import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_telemetry_ingestion_and_side_effects(async_client: AsyncClient, dispatcher_headers: dict):
    # 1. Create vehicle
    v_res = await async_client.post(
        "/api/v1/vehicles",
        json={"plate_no": "TEL-TRK-880", "type": "Electric Fleet", "capacity_kg": 5000.0},
        headers=dispatcher_headers
    )
    assert v_res.status_code == 201
    v_id = v_res.json()["id"]

    # 2. Ingest single telemetry ping
    tel_payload = {
        "vehicle_id": v_id,
        "lat": 37.7749,
        "lon": -122.4194,
        "speed": 62.4,
        "fuel_level": 94.0,
        "engine_temp": 88.5
    }

    t_res = await async_client.post("/api/v1/telemetry", json=tel_payload, headers=dispatcher_headers)
    assert t_res.status_code == 201
    t_data = t_res.json()
    assert t_data["vehicle_id"] == v_id
    assert t_data["speed"] == 62.4

    # 3. Verify vehicle coordinates updated automatically
    v_check = await async_client.get(f"/api/v1/vehicles/{v_id}", headers=dispatcher_headers)
    assert v_check.status_code == 200
    v_info = v_check.json()
    assert v_info["current_lat"] == 37.7749
    assert v_info["current_lon"] == -122.4194

    # 4. Batch telemetry ingestion
    batch_payload = {
        "items": [
            {
                "vehicle_id": v_id,
                "lat": 37.7780,
                "lon": -122.4150,
                "speed": 65.0,
                "fuel_level": 93.2,
                "engine_temp": 89.0
            }
        ]
    }
    b_res = await async_client.post("/api/v1/telemetry/batch", json=batch_payload, headers=dispatcher_headers)
    assert b_res.status_code == 201
    assert len(b_res.json()) == 1

    # 5. Fetch telemetry history for vehicle
    h_res = await async_client.get(f"/api/v1/vehicles/{v_id}/telemetry", headers=dispatcher_headers)
    assert h_res.status_code == 200
    assert len(h_res.json()) == 2
