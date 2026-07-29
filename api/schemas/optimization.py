from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class OrderNode(BaseModel):
    order_id: str = Field(..., json_schema_extra={"example": "ord-101"})
    order_code: Optional[str] = Field(default=None, json_schema_extra={"example": "ORD-2024-1001"})
    customer_name: Optional[str] = Field(default=None, json_schema_extra={"example": "Apex Logistics Inc."})
    lat: float = Field(..., ge=-90.0, le=90.0, json_schema_extra={"example": 37.7833})
    lon: float = Field(..., ge=-180.0, le=180.0, json_schema_extra={"example": -122.4167})
    weight_kg: float = Field(..., gt=0, json_schema_extra={"example": 650.0})
    tw_start_min: int = Field(default=0, ge=0, json_schema_extra={"example": 60})
    tw_end_min: int = Field(default=1440, ge=0, json_schema_extra={"example": 480})


class VehicleSpec(BaseModel):
    vehicle_id: str = Field(..., json_schema_extra={"example": "veh-201"})
    plate_no: Optional[str] = Field(default="TRK-2024-101", json_schema_extra={"example": "TRK-2024-101"})
    type: str = Field(default="Heavy Truck", json_schema_extra={"example": "Heavy Truck"})
    capacity_kg: float = Field(..., gt=0, json_schema_extra={"example": 15000.0})


class OptimizationRequest(BaseModel):
    depot_lat: float = Field(..., ge=-90.0, le=90.0, json_schema_extra={"example": 37.7749})
    depot_lon: float = Field(..., ge=-180.0, le=180.0, json_schema_extra={"example": -122.4194})
    vehicles: List[VehicleSpec]
    orders: List[OrderNode]
    avg_speed_kmh: float = Field(default=45.0, gt=0, json_schema_extra={"example": 45.0})
    time_limit_sec: int = Field(default=5, ge=1, le=60, json_schema_extra={"example": 5})
    persist_to_db: bool = Field(default=True, json_schema_extra={"example": True})


class RouteStop(BaseModel):
    stop_type: str  # DEPOT_START, DELIVERY, DEPOT_END
    order_id: Optional[str] = None
    order_code: Optional[str] = None
    customer_name: Optional[str] = None
    lat: float
    lon: float
    weight_kg: Optional[float] = None
    arrival_time_min: int


class VehicleRouteAssignment(BaseModel):
    vehicle_id: str
    vehicle_plate: Optional[str] = None
    vehicle_type: str
    stops: List[RouteStop]
    total_distance_km: float
    total_duration_min: float
    estimated_fuel_liters: float
    estimated_cost_usd: float


class OptimizationMetrics(BaseModel):
    total_distance_km: float
    total_duration_min: float
    unoptimized_distance_km: float
    distance_saved_km: float
    distance_saved_pct: float
    fuel_saved_liters: float
    co2_reduction_kg: float
    cost_saved_usd: float


class OptimizationResponse(BaseModel):
    optimizer_run_id: str
    status: str
    routes: List[VehicleRouteAssignment]
    unassigned_order_ids: List[str]
    metrics: OptimizationMetrics
    created_routes_in_db: Optional[int] = 0
