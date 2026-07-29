from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from db.models.prediction import Prediction
from ml.service import ml_service
from api.schemas.prediction import (
    ETAPredictionRequest,
    ETAPredictionResponse,
    FuelPredictionRequest,
    FuelPredictionResponse,
    MaintenanceRiskRequest,
    MaintenanceRiskResponse,
    DemandForecastRequest,
    DemandForecastResponse,
    PredictionRecordResponse,
)

router = APIRouter(prefix="/ml", tags=["Machine Learning & Predictions"])


@router.post("/predict/eta", response_model=ETAPredictionResponse, summary="Predict route duration and ETA")
async def predict_eta_endpoint(
    req: ETAPredictionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    res = ml_service.predict_eta(
        origin_lat=req.origin_lat,
        origin_lon=req.origin_lon,
        dest_lat=req.dest_lat,
        dest_lon=req.dest_lon,
        vehicle_type=req.vehicle_type,
        avg_speed_kmh=req.avg_speed_kmh,
        traffic_factor=req.traffic_factor,
        hour_of_day=req.hour_of_day,
        weather_factor=req.weather_factor,
    )

    # Persist prediction audit log to database
    record = Prediction(
        model_name="eta",
        entity_id=req.entity_id or "route-001",
        entity_type="route",
        prediction_json=res,
        confidence=res["confidence"],
        mlflow_run_id="run-eta-v1.0",
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    res["prediction_id"] = record.id
    return res


@router.post("/predict/fuel", response_model=FuelPredictionResponse, summary="Estimate trip fuel consumption")
async def predict_fuel_endpoint(
    req: FuelPredictionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    res = ml_service.predict_fuel(
        distance_km=req.distance_km,
        load_weight_kg=req.load_weight_kg,
        vehicle_type=req.vehicle_type,
        avg_speed_kmh=req.avg_speed_kmh,
        fuel_price_per_liter=req.fuel_price_per_liter,
    )

    # Persist prediction audit log to database
    record = Prediction(
        model_name="fuel",
        entity_id=req.entity_id or "vehicle-001",
        entity_type="vehicle",
        prediction_json=res,
        confidence=res["confidence"],
        mlflow_run_id="run-fuel-v1.0",
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    res["prediction_id"] = record.id
    return res


@router.post("/predict/maintenance", response_model=MaintenanceRiskResponse, summary="Predict vehicle breakdown risk & urgency")
async def predict_maintenance_endpoint(
    req: MaintenanceRiskRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    res = ml_service.predict_maintenance_risk(
        odometer_km=req.odometer_km,
        days_since_maintenance=req.days_since_maintenance,
        avg_engine_temp=req.avg_engine_temp,
        avg_speed_kmh=req.avg_speed_kmh,
    )

    # Persist prediction audit log to database
    record = Prediction(
        model_name="maintenance",
        entity_id=req.vehicle_id,
        entity_type="vehicle",
        prediction_json=res,
        confidence=res["confidence"],
        mlflow_run_id="run-maint-v1.0",
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    res["prediction_id"] = record.id
    return res


@router.post("/predict/demand", response_model=DemandForecastResponse, summary="Forecast order demand for zone & time")
async def predict_demand_endpoint(
    req: DemandForecastRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    res = ml_service.predict_demand(
        zone_id=req.zone_id,
        day_of_week=req.day_of_week,
        hour_of_day=req.hour_of_day,
    )

    # Persist prediction audit log to database
    record = Prediction(
        model_name="demand",
        entity_id=req.zone_id,
        entity_type="zone",
        prediction_json=res,
        confidence=res["confidence"],
        mlflow_run_id="run-demand-v1.0",
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    res["prediction_id"] = record.id
    return res


@router.get("/predictions", response_model=List[PredictionRecordResponse], summary="List stored ML prediction audit logs")
async def list_predictions(
    model_name: Optional[str] = Query(None, description="Filter by model name (eta, fuel, maintenance, demand)"),
    entity_id: Optional[str] = Query(None, description="Filter by entity ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Prediction)
    if model_name:
        stmt = stmt.where(Prediction.model_name == model_name)
    if entity_id:
        stmt = stmt.where(Prediction.entity_id == entity_id)

    stmt = stmt.order_by(Prediction.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/models/status", summary="Get trained ML models accuracy metrics & versions")
async def get_models_status(
    current_user: User = Depends(get_current_user),
):
    return ml_service.get_model_status()


@router.post("/retrain", summary="Trigger retraining pipeline for ML models")
async def retrain_models(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    metadata = ml_service.retrain()
    return {
        "status": "success",
        "message": "All ML models retrained and serialized successfully.",
        "metadata": metadata,
    }
