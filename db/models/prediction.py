import uuid
from datetime import datetime, timezone
from typing import Optional, Any
from sqlalchemy import String, Float, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    model_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # eta, fuel, demand, maintenance, delay
    entity_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)  # vehicle, order, route
    prediction_json: Mapped[Any] = mapped_column(JSON, nullable=False)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    mlflow_run_id: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


    def __repr__(self) -> str:
        return f"<Prediction model={self.model_name} entity={self.entity_type}:{self.entity_id} mlflow={self.mlflow_run_id}>"
