import uuid
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy import String, Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from db.base import Base


class VehicleStatus(str, enum.Enum):
    AVAILABLE = "AVAILABLE"
    IN_TRANSIT = "IN_TRANSIT"
    MAINTENANCE = "MAINTENANCE"
    INACTIVE = "INACTIVE"


class VehicleType(str, enum.Enum):
    SMALL_VAN = "Small Van"
    MINI_TRUCK = "Mini Truck"
    MEDIUM_TRUCK = "Medium Truck"
    HEAVY_TRUCK = "Heavy Truck"
    CONTAINER_TRUCK = "Container Truck"
    ELECTRIC_FLEET = "Electric Fleet"
    SEMI_TRAILER = "Semi Trailer"


class FuelType(str, enum.Enum):
    DIESEL = "Diesel"
    ELECTRIC = "Electric"
    HYBRID = "Hybrid"
    GASOLINE = "Gasoline"


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    plate_no: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    capacity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    fuel_type: Mapped[str] = mapped_column(String(30), nullable=False, default=FuelType.DIESEL.value)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default=VehicleStatus.AVAILABLE.value, index=True)
    current_lat: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    current_lon: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    last_maintenance_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)


    # Relationships
    drivers: Mapped[List["Driver"]] = relationship("Driver", back_populates="vehicle")
    routes: Mapped[List["Route"]] = relationship("Route", back_populates="vehicle")
    telemetry_logs: Mapped[List["Telemetry"]] = relationship("Telemetry", back_populates="vehicle", cascade="all, delete-orphan")
    maintenance_records: Mapped[List["MaintenanceRecord"]] = relationship("MaintenanceRecord", back_populates="vehicle", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Vehicle {self.plate_no} ({self.type}) status={self.status}>"
