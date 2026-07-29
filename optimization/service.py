import uuid
from datetime import datetime, date, timezone
from typing import List, Dict, Any, Optional

from optimization.vrptw_solver import VRPTWSolver, haversine_distance_km
from ml.service import ml_service


class OptimizationService:
    _instance: Optional["OptimizationService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(OptimizationService, cls).__new__(cls)
        return cls._instance

    def run_optimization(
        self,
        depot_lat: float,
        depot_lon: float,
        vehicles: List[Dict[str, Any]],
        orders: List[Dict[str, Any]],
        avg_speed_kmh: float = 45.0,
        time_limit_sec: int = 5,
    ) -> Dict[str, Any]:
        """
        Executes Google OR-Tools VRPTW optimization and integrates ML predictions.
        """
        solver = VRPTWSolver(
            depot_lat=depot_lat,
            depot_lon=depot_lon,
            vehicles=vehicles,
            orders=orders,
            avg_speed_kmh=avg_speed_kmh,
            time_limit_sec=time_limit_sec,
        )

        result = solver.solve()
        run_id = f"opt-run-{uuid.uuid4().hex[:8]}"

        if result["status"] == "INFEASIBLE" or not result["routes"]:
            return {
                "optimizer_run_id": run_id,
                "status": "INFEASIBLE",
                "routes": [],
                "unassigned_order_ids": [o.get("order_id") for o in orders],
                "metrics": {
                    "total_distance_km": 0.0,
                    "total_duration_min": 0.0,
                    "distance_saved_km": 0.0,
                    "distance_saved_pct": 0.0,
                    "fuel_saved_liters": 0.0,
                    "co2_reduction_kg": 0.0,
                    "cost_saved_usd": 0.0,
                },
            }

        # Calculate unoptimized baseline (direct point-to-point round trips for each order)
        unoptimized_dist_km = 0.0
        for o in orders:
            d = haversine_distance_km(depot_lat, depot_lon, o["lat"], o["lon"])
            unoptimized_dist_km += d * 2.0  # round trip

        total_dist_km = result["total_distance_km"]
        dist_saved_km = round(max(0.0, unoptimized_dist_km - total_dist_km), 2)
        dist_saved_pct = round((dist_saved_km / unoptimized_dist_km * 100.0), 1) if unoptimized_dist_km > 0 else 0.0

        # Estimate fuel and CO2 savings using ML Prediction Service
        ml_fuel_info = ml_service.predict_fuel(
            distance_km=max(1.0, dist_saved_km),
            load_weight_kg=10000.0,
            vehicle_type="Heavy Truck"
        )
        fuel_saved_l = ml_fuel_info["predicted_fuel_liters"] if dist_saved_km > 0 else 0.0
        co2_reduction_kg = round(fuel_saved_l * 2.68, 2)  # 2.68 kg CO2 per L diesel
        cost_saved_usd = ml_fuel_info["estimated_cost_usd"] if dist_saved_km > 0 else 0.0

        # Enrich vehicle routes with ML predictions
        enriched_routes = []
        for r in result["routes"]:
            v_type = r.get("vehicle_type", "Heavy Truck")
            r_dist = r["distance_km"]

            ml_r_fuel = ml_service.predict_fuel(
                distance_km=max(1.0, r_dist),
                load_weight_kg=8000.0,
                vehicle_type=v_type
            )

            enriched_routes.append({
                "vehicle_id": r["vehicle_id"],
                "vehicle_plate": r["vehicle_plate"],
                "vehicle_type": v_type,
                "stops": r["stops"],
                "total_distance_km": r_dist,
                "total_duration_min": r["duration_min"],
                "estimated_fuel_liters": ml_r_fuel["predicted_fuel_liters"],
                "estimated_cost_usd": ml_r_fuel["estimated_cost_usd"],
            })

        return {
            "optimizer_run_id": run_id,
            "status": result["status"],
            "routes": enriched_routes,
            "unassigned_order_ids": result["unassigned_orders"],
            "metrics": {
                "total_distance_km": total_dist_km,
                "total_duration_min": result["total_duration_min"],
                "unoptimized_distance_km": round(unoptimized_dist_km, 2),
                "distance_saved_km": dist_saved_km,
                "distance_saved_pct": dist_saved_pct,
                "fuel_saved_liters": fuel_saved_l,
                "co2_reduction_kg": co2_reduction_kg,
                "cost_saved_usd": cost_saved_usd,
            },
        }


# Global Singleton Accessor
optimization_service = OptimizationService()
