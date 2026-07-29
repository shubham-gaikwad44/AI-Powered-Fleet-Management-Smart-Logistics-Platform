from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class TelemetryBase(BaseModel):
    vehicle_id: str = Field(..., json_schema_extra={"example": "3fa85f64-5717-4562-b3fc-2c963f66afa6"})
    lat: float = Field(..., ge=-90.0, le=90.0, json_schema_extra={"example": 37.7749})
    lon: float = Field(..., ge=-180.0, le=180.0, json_schema_extra={"example": -122.4194})
    speed: float = Field(..., ge=0.0, json_schema_extra={"example": 65.5})
    fuel_level: float = Field(..., ge=0.0, le=100.0, json_schema_extra={"example": 82.4})
    engine_temp: float = Field(..., json_schema_extra={"example": 91.2})
    timestamp: Optional[datetime] = Field(default=None)


class TelemetryCreate(TelemetryBase):
    pass


class TelemetryBatchCreate(BaseModel):
    items: List[TelemetryCreate]


class TelemetryResponse(TelemetryBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    timestamp: datetime
    created_at: datetime
