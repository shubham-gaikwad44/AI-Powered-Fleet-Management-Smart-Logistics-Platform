import pytest
from httpx import AsyncClient

from optimization.vrptw_solver import VRPTWSolver
from optimization.service import optimization_service


def test_vrptw_solver_direct():
    depot_lat, depot_lon = 37.7749, -122.4194

    vehicles = [
        {"vehicle_id": "v1", "plate_no": "TRK-01", "type": "Heavy Truck", "capacity_kg": 15000.0},
        {"vehicle_id": "v2", "plate_no": "TRK-02", "type": "Medium Truck", "capacity_kg": 8000.0},
    ]

    orders = [
        {"order_id": "o1", "order_code": "ORD-01", "lat": 37.7833, "lon": -122.4167, "weight_kg": 2000.0, "tw_start_min": 0, "tw_end_min": 240},
        {"order_id": "o2", "order_code": "ORD-02", "lat": 37.7650, "lon": -122.4000, "weight_kg": 3500.0, "tw_start_min": 30, "tw_end_min": 300},
        {"order_id": "o3", "order_code": "ORD-03", "lat": 37.7500, "lon": -122.4300, "weight_kg": 1500.0, "tw_start_min": 0, "tw_end_min": 180},
    ]

    solver = VRPTWSolver(
        depot_lat=depot_lat,
        depot_lon=depot_lon,
        vehicles=vehicles,
        orders=orders,
        avg_speed_kmh=50.0,
        time_limit_sec=3,
    )

    res = solver.solve()
    assert res["status"] in ["OPTIMAL", "FEASIBLE"]
    assert len(res["routes"]) >= 1
    assert res["total_distance_km"] > 0
    assert len(res["unassigned_orders"]) == 0


def test_optimization_service_gains():
    depot_lat, depot_lon = 37.7749, -122.4194
    vehicles = [{"vehicle_id": "v1", "plate_no": "TRK-01", "type": "Heavy Truck", "capacity_kg": 20000.0}]
    orders = [
        {"order_id": "o1", "lat": 37.7833, "lon": -122.4167, "weight_kg": 1000.0},
        {"order_id": "o2", "lat": 37.7650, "lon": -122.4000, "weight_kg": 1500.0},
    ]

    res = optimization_service.run_optimization(
        depot_lat=depot_lat,
        depot_lon=depot_lon,
        vehicles=vehicles,
        orders=orders
    )

    assert "optimizer_run_id" in res
    assert res["status"] in ["OPTIMAL", "FEASIBLE"]
    metrics = res["metrics"]
    assert metrics["total_distance_km"] > 0
    assert "distance_saved_km" in metrics
    assert "fuel_saved_liters" in metrics
    assert "co2_reduction_kg" in metrics


@pytest.mark.asyncio
async def test_optimization_api_endpoints_and_db_persistence(async_client: AsyncClient, dispatcher_headers: dict):
    # 1. Create a vehicle to bind optimization to
    v_res = await async_client.post(
        "/api/v1/vehicles",
        json={"plate_no": "OPT-TRK-900", "type": "Heavy Truck", "capacity_kg": 25000.0},
        headers=dispatcher_headers
    )
    assert v_res.status_code == 201
    v_id = v_res.json()["id"]

    # 2. Trigger VRPTW Route Optimization Solve
    solve_payload = {
        "depot_lat": 37.7749,
        "depot_lon": -122.4194,
        "vehicles": [
            {"vehicle_id": v_id, "plate_no": "OPT-TRK-900", "type": "Heavy Truck", "capacity_kg": 25000.0}
        ],
        "orders": [
            {
                "order_id": "ord-test-01",
                "order_code": "ORD-OPT-101",
                "customer_name": "San Francisco Hub",
                "lat": 37.7833,
                "lon": -122.4167,
                "weight_kg": 3500.0,
                "tw_start_min": 0,
                "tw_end_min": 360
            },
            {
                "order_id": "ord-test-02",
                "order_code": "ORD-OPT-102",
                "customer_name": "Oakland Port",
                "lat": 37.8044,
                "lon": -122.2712,
                "weight_kg": 4200.0,
                "tw_start_min": 30,
                "tw_end_min": 480
            }
        ],
        "avg_speed_kmh": 50.0,
        "time_limit_sec": 3,
        "persist_to_db": True
    }

    solve_res = await async_client.post("/api/v1/optimization/solve", json=solve_payload, headers=dispatcher_headers)
    assert solve_res.status_code == 200
    solve_data = solve_res.json()
    assert solve_data["status"] in ["OPTIMAL", "FEASIBLE"]
    assert solve_data["created_routes_in_db"] >= 1
    run_id = solve_data["optimizer_run_id"]

    # 3. List Optimization Runs
    runs_res = await async_client.get("/api/v1/optimization/runs", headers=dispatcher_headers)
    assert runs_res.status_code == 200
    runs = runs_res.json()
    assert run_id in runs

    # 4. Fetch Routes created by run_id
    r_res = await async_client.get(f"/api/v1/optimization/runs/{run_id}", headers=dispatcher_headers)
    assert r_res.status_code == 200
    created_routes = r_res.json()
    assert len(created_routes) >= 1
    assert created_routes[0]["vehicle_id"] == v_id
