from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from db.models.order import OrderStatus


class OrderBase(BaseModel):
    order_code: str = Field(..., min_length=2, max_length=50, json_schema_extra={"example": "ORD-2024-1001"})
    customer_name: Optional[str] = Field(default=None, max_length=100, json_schema_extra={"example": "Apex Logistics Inc."})
    pickup_lat: float = Field(..., ge=-90.0, le=90.0, json_schema_extra={"example": 37.7749})
    pickup_lon: float = Field(..., ge=-180.0, le=180.0, json_schema_extra={"example": -122.4194})
    dropoff_lat: float = Field(..., ge=-90.0, le=90.0, json_schema_extra={"example": 37.3382})
    dropoff_lon: float = Field(..., ge=-180.0, le=180.0, json_schema_extra={"example": -121.8863})
    weight_kg: float = Field(..., gt=0, json_schema_extra={"example": 450.5})
    time_window_start: datetime
    time_window_end: datetime
    status: str = Field(default=OrderStatus.PENDING.value, json_schema_extra={"example": "PENDING"})


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    customer_name: Optional[str] = Field(None, max_length=100)
    pickup_lat: Optional[float] = Field(None, ge=-90.0, le=90.0)
    pickup_lon: Optional[float] = Field(None, ge=-180.0, le=180.0)
    dropoff_lat: Optional[float] = Field(None, ge=-90.0, le=90.0)
    dropoff_lon: Optional[float] = Field(None, ge=-180.0, le=180.0)
    weight_kg: Optional[float] = Field(None, gt=0)
    time_window_start: Optional[datetime] = None
    time_window_end: Optional[datetime] = None
    status: Optional[str] = None


class OrderResponse(OrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
