from datetime import datetime, date
from typing import Optional, Any, List
from pydantic import BaseModel, Field, ConfigDict
from db.models.route import RouteStatus


class RouteBase(BaseModel):
    vehicle_id: str = Field(..., json_schema_extra={"example": "3fa85f64-5717-4562-b3fc-2c963f66afa6"})
    driver_id: Optional[str] = Field(default=None, json_schema_extra={"example": "4ba85f64-5717-4562-b3fc-2c963f66afa7"})
    route_date: date = Field(default_factory=date.today, json_schema_extra={"example": "2026-07-29"})
    sequence_json: Any = Field(default_factory=list, json_schema_extra={"example": [{"order_id": "ord-101", "type": "pickup"}]})
    total_distance_km: float = Field(..., ge=0, json_schema_extra={"example": 142.8})
    total_duration_min: float = Field(..., ge=0, json_schema_extra={"example": 185.0})
    optimizer_run_id: Optional[str] = Field(default=None, json_schema_extra={"example": "opt-run-8821"})
    status: str = Field(default=RouteStatus.PLANNED.value, json_schema_extra={"example": "PLANNED"})


class RouteCreate(RouteBase):
    pass


class RouteUpdate(BaseModel):
    driver_id: Optional[str] = None
    route_date: Optional[date] = None
    sequence_json: Optional[Any] = None
    total_distance_km: Optional[float] = Field(None, ge=0)
    total_duration_min: Optional[float] = Field(None, ge=0)
    optimizer_run_id: Optional[str] = None
    status: Optional[str] = None


class RouteResponse(RouteBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
