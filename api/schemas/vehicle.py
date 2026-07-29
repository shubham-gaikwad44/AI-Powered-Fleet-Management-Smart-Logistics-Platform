from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from db.models.vehicle import VehicleStatus, VehicleType, FuelType


class VehicleBase(BaseModel):
    plate_no: str = Field(..., min_length=2, max_length=20, json_schema_extra={"example": "TRK-2024-8901"})
    type: str = Field(..., json_schema_extra={"example": "Heavy Truck"})
    capacity_kg: float = Field(..., gt=0, json_schema_extra={"example": 15000.0})
    fuel_type: str = Field(default=FuelType.DIESEL.value, json_schema_extra={"example": "Diesel"})
    status: str = Field(default=VehicleStatus.AVAILABLE.value, json_schema_extra={"example": "AVAILABLE"})
    current_lat: Optional[float] = Field(default=None, ge=-90.0, le=90.0, json_schema_extra={"example": 37.7749})
    current_lon: Optional[float] = Field(default=None, ge=-180.0, le=180.0, json_schema_extra={"example": -122.4194})


class VehicleCreate(VehicleBase):
    pass


class VehicleUpdate(BaseModel):
    plate_no: Optional[str] = Field(None, min_length=2, max_length=20)
    type: Optional[str] = None
    capacity_kg: Optional[float] = Field(None, gt=0)
    fuel_type: Optional[str] = None
    status: Optional[str] = None
    current_lat: Optional[float] = Field(None, ge=-90.0, le=90.0)
    current_lon: Optional[float] = Field(None, ge=-180.0, le=180.0)


class VehicleResponse(VehicleBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    last_maintenance_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
