from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class MaintenanceBase(BaseModel):
    vehicle_id: str = Field(..., json_schema_extra={"example": "3fa85f64-5717-4562-b3fc-2c963f66afa6"})
    type: str = Field(..., json_schema_extra={"example": "PREVENTIVE"})  # PREVENTIVE, REPAIR, INSPECTION
    description: Optional[str] = Field(default=None, json_schema_extra={"example": "Engine oil filter replacement & brake pad check"})
    cost: float = Field(default=0.0, ge=0.0, json_schema_extra={"example": 350.0})
    odometer_km: float = Field(..., ge=0.0, json_schema_extra={"example": 45200.0})
    maintenance_date: Optional[datetime] = Field(default=None)


class MaintenanceCreate(MaintenanceBase):
    update_vehicle_status: Optional[str] = Field(default=None, json_schema_extra={"example": "AVAILABLE"})


class MaintenanceUpdate(BaseModel):
    type: Optional[str] = None
    description: Optional[str] = None
    cost: Optional[float] = Field(None, ge=0.0)
    odometer_km: Optional[float] = Field(None, ge=0.0)
    maintenance_date: Optional[datetime] = None


class MaintenanceResponse(MaintenanceBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    maintenance_date: datetime
    created_at: datetime
