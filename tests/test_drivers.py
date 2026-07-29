import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_driver_crud_and_assignment(async_client: AsyncClient, admin_headers: dict):
    # 1. Create a vehicle to assign driver to
    v_res = await async_client.post(
        "/api/v1/vehicles",
        json={"plate_no": "DRV-TRK-900", "type": "Medium Truck", "capacity_kg": 8000.0},
        headers=admin_headers
    )
    assert v_res.status_code == 201
    v_id = v_res.json()["id"]

    # 2. Register driver
    d_res = await async_client.post(
        "/api/v1/drivers",
        json={
            "name": "Marcus Aurelius",
            "license_no": "DL-MARCUS-001",
            "status": "AVAILABLE"
        },
        headers=admin_headers
    )
    assert d_res.status_code == 201
    d_data = d_res.json()
    d_id = d_data["id"]
    assert d_data["name"] == "Marcus Aurelius"
    assert d_data["vehicle_id"] is None

    # 3. Assign vehicle to driver
    assign_res = await async_client.post(
        f"/api/v1/drivers/{d_id}/assign",
        json={"vehicle_id": v_id},
        headers=admin_headers
    )
    assert assign_res.status_code == 200
    assert assign_res.json()["vehicle_id"] == v_id

    # 4. List drivers by search
    list_res = await async_client.get("/api/v1/drivers?search=Marcus", headers=admin_headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1

    # 5. Delete driver
    del_res = await async_client.delete(f"/api/v1/drivers/{d_id}", headers=admin_headers)
    assert del_res.status_code == 204
