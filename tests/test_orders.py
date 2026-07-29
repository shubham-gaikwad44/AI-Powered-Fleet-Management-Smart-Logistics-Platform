import pytest
from datetime import datetime, timezone, timedelta
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_order_crud_lifecycle(async_client: AsyncClient, dispatcher_headers: dict):
    now = datetime.now(timezone.utc)
    tw_start = (now + timedelta(hours=1)).isoformat()
    tw_end = (now + timedelta(hours=5)).isoformat()

    # 1. Create Order
    order_payload = {
        "order_code": "ORD-TEST-9901",
        "customer_name": "Acme Logistics Ltd",
        "pickup_lat": 37.7749,
        "pickup_lon": -122.4194,
        "dropoff_lat": 37.3382,
        "dropoff_lon": -121.8863,
        "weight_kg": 650.0,
        "time_window_start": tw_start,
        "time_window_end": tw_end,
        "status": "PENDING"
    }

    create_res = await async_client.post("/api/v1/orders", json=order_payload, headers=dispatcher_headers)
    assert create_res.status_code == 201
    order_data = create_res.json()
    order_id = order_data["id"]
    assert order_data["order_code"] == "ORD-TEST-9901"
    assert order_data["weight_kg"] == 650.0

    # 2. Get Order
    get_res = await async_client.get(f"/api/v1/orders/{order_id}", headers=dispatcher_headers)
    assert get_res.status_code == 200
    assert get_res.json()["customer_name"] == "Acme Logistics Ltd"

    # 3. Update Order Status
    update_res = await async_client.put(
        f"/api/v1/orders/{order_id}",
        json={"status": "IN_TRANSIT"},
        headers=dispatcher_headers
    )
    assert update_res.status_code == 200
    assert update_res.json()["status"] == "IN_TRANSIT"

    # 4. List Orders with status filter
    list_res = await async_client.get("/api/v1/orders?status=IN_TRANSIT", headers=dispatcher_headers)
    assert list_res.status_code == 200
    items = list_res.json()
    assert any(o["id"] == order_id for o in items)

    # 5. Delete Order
    del_res = await async_client.delete(f"/api/v1/orders/{order_id}", headers=dispatcher_headers)
    assert del_res.status_code == 204
