from typing import List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from db.models.telemetry import Telemetry
from db.models.vehicle import Vehicle
from api.schemas.telemetry import TelemetryCreate, TelemetryBatchCreate, TelemetryResponse

router = APIRouter(prefix="/telemetry", tags=["Telemetry & Tracking"])


@router.post("", response_model=TelemetryResponse, status_code=status.HTTP_201_CREATED, summary="Ingest single vehicle telemetry ping")
async def ingest_telemetry(
    telemetry_in: TelemetryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vehicle = await db.get(Vehicle, telemetry_in.vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with ID '{telemetry_in.vehicle_id}' not found."
        )

    data = telemetry_in.model_dump()
    if not data.get("timestamp"):
        data["timestamp"] = datetime.now(timezone.utc)

    telemetry = Telemetry(**data)
    db.add(telemetry)

    # Automatic side effect: Update vehicle's latest real-time coordinates
    vehicle.current_lat = telemetry.lat
    vehicle.current_lon = telemetry.lon

    await db.commit()
    await db.refresh(telemetry)
    return telemetry


@router.post("/batch", response_model=List[TelemetryResponse], status_code=status.HTTP_201_CREATED, summary="Batch ingest telemetry stream")
async def ingest_telemetry_batch(
    batch_in: TelemetryBatchCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    results = []
    vehicle_map = {}

    for item in batch_in.items:
        v_id = item.vehicle_id
        if v_id not in vehicle_map:
            vehicle = await db.get(Vehicle, v_id)
            if not vehicle:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Vehicle with ID '{v_id}' not found."
                )
            vehicle_map[v_id] = vehicle

        data = item.model_dump()
        if not data.get("timestamp"):
            data["timestamp"] = datetime.now(timezone.utc)

        telemetry = Telemetry(**data)
        db.add(telemetry)
        results.append(telemetry)

        # Update vehicle latest lat/lon
        vehicle = vehicle_map[v_id]
        vehicle.current_lat = telemetry.lat
        vehicle.current_lon = telemetry.lon

    await db.commit()
    for res in results:
        await db.refresh(res)

    return results


@router.get("/latest", response_model=List[TelemetryResponse], summary="Get latest telemetry snapshot for vehicles")
async def get_latest_telemetry(
    vehicle_ids: Optional[List[str]] = Query(None, description="Optional list of vehicle IDs"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    subq = select(
        Telemetry.vehicle_id,
        func.max(Telemetry.timestamp).label("max_ts")
    ).group_by(Telemetry.vehicle_id)

    if vehicle_ids:
        subq = subq.where(Telemetry.vehicle_id.in_(vehicle_ids))

    subq = subq.subquery()

    stmt = (
        select(Telemetry)
        .join(subq, (Telemetry.vehicle_id == subq.c.vehicle_id) & (Telemetry.timestamp == subq.c.max_ts))
    )

    result = await db.execute(stmt)
    return result.scalars().all()
