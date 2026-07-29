from typing import List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from db.models.maintenance import MaintenanceRecord
from db.models.vehicle import Vehicle
from api.schemas.maintenance import MaintenanceCreate, MaintenanceUpdate, MaintenanceResponse

router = APIRouter(prefix="/maintenance", tags=["Maintenance"])


@router.get("", response_model=List[MaintenanceResponse], summary="List maintenance logs across fleet")
async def list_maintenance_records(
    vehicle_id: Optional[str] = Query(None, description="Filter by vehicle ID"),
    type: Optional[str] = Query(None, description="Filter by type (PREVENTIVE, REPAIR, INSPECTION)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(MaintenanceRecord)
    if vehicle_id:
        stmt = stmt.where(MaintenanceRecord.vehicle_id == vehicle_id)
    if type:
        stmt = stmt.where(MaintenanceRecord.type == type)

    stmt = stmt.order_by(MaintenanceRecord.maintenance_date.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("", response_model=MaintenanceResponse, status_code=status.HTTP_201_CREATED, summary="Log a maintenance service event")
async def log_maintenance(
    record_in: MaintenanceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    vehicle = await db.get(Vehicle, record_in.vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with ID '{record_in.vehicle_id}' not found."
        )

    data = record_in.model_dump(exclude={"update_vehicle_status"})
    if not data.get("maintenance_date"):
        data["maintenance_date"] = datetime.now(timezone.utc)

    record = MaintenanceRecord(**data)
    db.add(record)

    # Side effect: Update vehicle's last_maintenance_at timestamp
    vehicle.last_maintenance_at = record.maintenance_date

    # Side effect: Update vehicle status if requested
    if record_in.update_vehicle_status:
        vehicle.status = record_in.update_vehicle_status

    await db.commit()
    await db.refresh(record)
    return record


@router.get("/{record_id}", response_model=MaintenanceResponse, summary="Get maintenance record details")
async def get_maintenance_record(
    record_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    record = await db.get(MaintenanceRecord, record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Maintenance record with ID '{record_id}' not found."
        )
    return record


@router.put("/{record_id}", response_model=MaintenanceResponse, summary="Update maintenance record")
async def update_maintenance_record(
    record_id: str,
    record_in: MaintenanceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    record = await db.get(MaintenanceRecord, record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Maintenance record with ID '{record_id}' not found."
        )

    update_data = record_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(record, field, value)

    await db.commit()
    await db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete maintenance record")
async def delete_maintenance_record(
    record_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    record = await db.get(MaintenanceRecord, record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Maintenance record with ID '{record_id}' not found."
        )

    await db.delete(record)
    await db.commit()
    return None
