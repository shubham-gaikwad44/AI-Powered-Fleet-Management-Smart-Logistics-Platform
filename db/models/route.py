import uuid
from datetime import datetime, date, timezone
from typing import Optional, Any
from sqlalchemy import String, Float, Date, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from db.base import Base


class RouteStatus(str, enum.Enum):
    PLANNED = "PLANNED"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    vehicle_id: Mapped[str] = mapped_column(String(36), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    driver_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("drivers.id", ondelete="SET NULL"), nullable=True)
    route_date: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    sequence_json: Mapped[Any] = mapped_column(JSON, nullable=False)
    total_distance_km: Mapped[float] = mapped_column(Float, nullable=False)
    total_duration_min: Mapped[float] = mapped_column(Float, nullable=False)
    optimizer_run_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default=RouteStatus.PLANNED.value)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)


    # Relationships
    vehicle: Mapped["Vehicle"] = relationship("Vehicle", back_populates="routes")
    driver: Mapped[Optional["Driver"]] = relationship("Driver", back_populates="routes")

    def __repr__(self) -> str:
        return f"<Route {self.id} vehicle={self.vehicle_id} dist={self.total_distance_km}km status={self.status}>"
