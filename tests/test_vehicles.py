import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_vehicle_crud_lifecycle(async_client: AsyncClient, admin_headers: dict):
    # 1. Create vehicle
    create_payload = {
        "plate_no": "TEST-TRK-101",
        "type": "Heavy Truck",
        "capacity_kg": 12000.0,
        "fuel_type": "Diesel",
        "status": "AVAILABLE"
    }
    create_res = await async_client.post("/api/v1/vehicles", json=create_payload, headers=admin_headers)
    assert create_res.status_code == 201
    vehicle_data = create_res.json()
    v_id = vehicle_data["id"]
    assert vehicle_data["plate_no"] == "TEST-TRK-101"

    # 2. Get vehicle detail
    get_res = await async_client.get(f"/api/v1/vehicles/{v_id}", headers=admin_headers)
    assert get_res.status_code == 200
    assert get_res.json()["type"] == "Heavy Truck"

    # 3. List vehicles with filter
    list_res = await async_client.get("/api/v1/vehicles?search=TEST-TRK", headers=admin_headers)
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) >= 1
    assert items[0]["plate_no"] == "TEST-TRK-101"

    # 4. Update vehicle
    update_res = await async_client.put(
        f"/api/v1/vehicles/{v_id}",
        json={"status": "IN_TRANSIT", "capacity_kg": 14000.0},
        headers=admin_headers
    )
    assert update_res.status_code == 200
    updated_data = update_res.json()
    assert updated_data["status"] == "IN_TRANSIT"
    assert updated_data["capacity_kg"] == 14000.0

    # 5. Delete vehicle
    del_res = await async_client.delete(f"/api/v1/vehicles/{v_id}", headers=admin_headers)
    assert del_res.status_code == 204

    # 6. Verify deleted
    get_del_res = await async_client.get(f"/api/v1/vehicles/{v_id}", headers=admin_headers)
    assert get_del_res.status_code == 404


@pytest.mark.asyncio
async def test_duplicate_vehicle_plate_error(async_client: AsyncClient, admin_headers: dict):
    payload = {
        "plate_no": "DUP-PLATE-01",
        "type": "Small Van",
        "capacity_kg": 2000.0
    }
    res1 = await async_client.post("/api/v1/vehicles", json=payload, headers=admin_headers)
    assert res1.status_code == 201

    res2 = await async_client.post("/api/v1/vehicles", json=payload, headers=admin_headers)
    assert res2.status_code == 400
    assert "already exists" in res2.json()["detail"]
