import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_maintenance_logging_and_side_effects(async_client: AsyncClient, admin_headers: dict):
    # 1. Create vehicle
    v_res = await async_client.post(
        "/api/v1/vehicles",
        json={"plate_no": "MNT-TRK-990", "type": "Semi Trailer", "capacity_kg": 25000.0, "status": "AVAILABLE"},
        headers=admin_headers
    )
    assert v_res.status_code == 201
    v_id = v_res.json()["id"]

    # 2. Log maintenance service
    m_payload = {
        "vehicle_id": v_id,
        "type": "PREVENTIVE",
        "description": "50,000 km full engine & transmission maintenance service",
        "cost": 1250.0,
        "odometer_km": 50120.0,
        "update_vehicle_status": "MAINTENANCE"
    }

    m_res = await async_client.post("/api/v1/maintenance", json=m_payload, headers=admin_headers)
    assert m_res.status_code == 201
    m_data = m_res.json()
    assert m_data["vehicle_id"] == v_id
    assert m_data["cost"] == 1250.0

    # 3. Verify vehicle status and last_maintenance_at updated
    v_check = await async_client.get(f"/api/v1/vehicles/{v_id}", headers=admin_headers)
    assert v_check.status_code == 200
    v_info = v_check.json()
    assert v_info["status"] == "MAINTENANCE"
    assert v_info["last_maintenance_at"] is not None

    # 4. List maintenance records for vehicle
    h_res = await async_client.get(f"/api/v1/vehicles/{v_id}/maintenance", headers=admin_headers)
    assert h_res.status_code == 200
    assert len(h_res.json()) == 1
