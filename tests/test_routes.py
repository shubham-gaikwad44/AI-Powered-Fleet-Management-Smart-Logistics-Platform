import pytest
from datetime import date
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_route_crud_lifecycle(async_client: AsyncClient, dispatcher_headers: dict):
    # 1. Create vehicle
    v_res = await async_client.post(
        "/api/v1/vehicles",
        json={"plate_no": "RTE-TRK-701", "type": "Container Truck", "capacity_kg": 20000.0},
        headers=dispatcher_headers
    )
    assert v_res.status_code == 201
    v_id = v_res.json()["id"]

    # 2. Create route
    route_payload = {
        "vehicle_id": v_id,
        "route_date": str(date.today()),
        "sequence_json": [
            {"stop": 1, "type": "pickup", "lat": 37.7749, "lon": -122.4194},
            {"stop": 2, "type": "dropoff", "lat": 37.3382, "lon": -121.8863}
        ],
        "total_distance_km": 88.5,
        "total_duration_min": 72.0,
        "status": "PLANNED"
    }

    create_res = await async_client.post("/api/v1/routes", json=route_payload, headers=dispatcher_headers)
    assert create_res.status_code == 201
    r_data = create_res.json()
    r_id = r_data["id"]
    assert r_data["vehicle_id"] == v_id
    assert r_data["total_distance_km"] == 88.5

    # 3. Update route status
    update_res = await async_client.put(
        f"/api/v1/routes/{r_id}",
        json={"status": "ACTIVE"},
        headers=dispatcher_headers
    )
    assert update_res.status_code == 200
    assert update_res.json()["status"] == "ACTIVE"

    # 4. List routes for vehicle
    list_res = await async_client.get(f"/api/v1/routes?vehicle_id={v_id}", headers=dispatcher_headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1

    # 5. Delete route
    del_res = await async_client.delete(f"/api/v1/routes/{r_id}", headers=dispatcher_headers)
    assert del_res.status_code == 204
