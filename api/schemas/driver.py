from datetime import datetime, time
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from db.models.driver import DriverStatus


class DriverBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, json_schema_extra={"example": "Alexander Wright"})
    license_no: str = Field(..., min_length=3, max_length=50, json_schema_extra={"example": "DL-90821-AZ"})
    status: str = Field(default=DriverStatus.AVAILABLE.value, json_schema_extra={"example": "AVAILABLE"})
    shift_start: Optional[time] = Field(default=None, json_schema_extra={"example": "08:00:00"})
    shift_end: Optional[time] = Field(default=None, json_schema_extra={"example": "17:00:00"})


class DriverCreate(DriverBase):
    vehicle_id: Optional[str] = None


class DriverUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    license_no: Optional[str] = Field(None, min_length=3, max_length=50)
    status: Optional[str] = None
    vehicle_id: Optional[str] = None
    shift_start: Optional[time] = None
    shift_end: Optional[time] = None


class DriverVehicleAssign(BaseModel):
    vehicle_id: Optional[str] = Field(None, json_schema_extra={"example": "3fa85f64-5717-4562-b3fc-2c963f66afa6"})


class DriverResponse(DriverBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    vehicle_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
