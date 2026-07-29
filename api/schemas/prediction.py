from datetime import datetime
from typing import Optional, Any, Dict, List
from pydantic import BaseModel, Field, ConfigDict


# ETA Prediction Schemas
class ETAPredictionRequest(BaseModel):
    origin_lat: float = Field(..., ge=-90.0, le=90.0, json_schema_extra={"example": 37.7749})
    origin_lon: float = Field(..., ge=-180.0, le=180.0, json_schema_extra={"example": -122.4194})
    dest_lat: float = Field(..., ge=-90.0, le=90.0, json_schema_extra={"example": 37.3382})
    dest_lon: float = Field(..., ge=-180.0, le=180.0, json_schema_extra={"example": -121.8863})
    vehicle_type: str = Field(default="Heavy Truck", json_schema_extra={"example": "Heavy Truck"})
    avg_speed_kmh: float = Field(default=60.0, gt=0, json_schema_extra={"example": 65.0})
    traffic_factor: float = Field(default=1.2, ge=1.0, le=3.0, json_schema_extra={"example": 1.25})
    hour_of_day: int = Field(default=14, ge=0, le=23, json_schema_extra={"example": 14})
    weather_factor: float = Field(default=1.0, ge=1.0, le=2.0, json_schema_extra={"example": 1.0})
    entity_id: Optional[str] = Field(default="route-001", json_schema_extra={"example": "route-001"})


class ETAPredictionResponse(BaseModel):
    distance_km: float
    predicted_duration_minutes: float
    predicted_duration_hours: float
    confidence: float
    traffic_factor: float
    weather_factor: float
    prediction_id: Optional[str] = None


# Fuel Prediction Schemas
class FuelPredictionRequest(BaseModel):
    distance_km: float = Field(..., gt=0, json_schema_extra={"example": 142.5})
    load_weight_kg: float = Field(..., ge=0, json_schema_extra={"example": 12500.0})
    vehicle_type: str = Field(default="Heavy Truck", json_schema_extra={"example": "Heavy Truck"})
    avg_speed_kmh: float = Field(default=65.0, gt=0, json_schema_extra={"example": 65.0})
    fuel_price_per_liter: float = Field(default=1.45, gt=0, json_schema_extra={"example": 1.45})
    entity_id: Optional[str] = Field(default="veh-101", json_schema_extra={"example": "veh-101"})


class FuelPredictionResponse(BaseModel):
    distance_km: float
    load_weight_kg: float
    vehicle_type: str
    predicted_fuel_liters: float
    estimated_cost_usd: float
    confidence: float
    prediction_id: Optional[str] = None


# Maintenance Risk Schemas
class MaintenanceRiskRequest(BaseModel):
    odometer_km: float = Field(..., ge=0, json_schema_extra={"example": 145000.0})
    days_since_maintenance: float = Field(..., ge=0, json_schema_extra={"example": 120.0})
    avg_engine_temp: float = Field(default=90.0, ge=40.0, le=150.0, json_schema_extra={"example": 98.5})
    avg_speed_kmh: float = Field(default=60.0, gt=0, json_schema_extra={"example": 65.0})
    vehicle_id: str = Field(..., json_schema_extra={"example": "veh-101"})


class MaintenanceRiskResponse(BaseModel):
    risk_score: float
    urgency_level: str
    recommended_action: str
    confidence: float
    prediction_id: Optional[str] = None


# Demand Forecast Schemas
class DemandForecastRequest(BaseModel):
    zone_id: str = Field(..., json_schema_extra={"example": "ZONE-01"})
    day_of_week: int = Field(..., ge=0, le=6, json_schema_extra={"example": 1})  # 0=Monday
    hour_of_day: int = Field(..., ge=0, le=23, json_schema_extra={"example": 9})


class DemandForecastResponse(BaseModel):
    zone_id: str
    day_of_week: int
    hour_of_day: int
    predicted_order_volume: int
    demand_peak_level: str
    confidence: float
    prediction_id: Optional[str] = None


# DB Prediction Audit Log Schema
class PredictionRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    model_name: str
    entity_id: str
    entity_type: str
    prediction_json: Any
    confidence: Optional[float] = None
    mlflow_run_id: str
    created_at: datetime
