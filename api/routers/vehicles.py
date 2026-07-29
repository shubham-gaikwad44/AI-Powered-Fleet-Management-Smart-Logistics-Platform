from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from db.models.vehicle import Vehicle
from db.models.telemetry import Telemetry
from db.models.maintenance import MaintenanceRecord
from api.schemas.vehicle import VehicleCreate, VehicleUpdate, VehicleResponse
from api.schemas.telemetry import TelemetryResponse
from api.schemas.maintenance import MaintenanceResponse

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.get("", response_model=List[VehicleResponse], summary="List vehicles with optional filtering")
async def list_vehicles(
    status: Optional[str] = Query(None, description="Filter by vehicle status (AVAILABLE, IN_TRANSIT, etc.)"),
    type: Optional[str] = Query(None, description="Filter by vehicle type"),
    search: Optional[str] = Query(None, description="Search by plate number"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Vehicle)
    if status:
        stmt = stmt.where(Vehicle.status == status)
    if type:
        stmt = stmt.where(Vehicle.type == type)
    if search:
        stmt = stmt.where(Vehicle.plate_no.ilike(f"%{search}%"))

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED, summary="Create a new vehicle")
async def create_vehicle(
    vehicle_in: VehicleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DISPATCHER)),
):
    result = await db.execute(select(Vehicle).where(Vehicle.plate_no == vehicle_in.plate_no))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Vehicle with plate number '{vehicle_in.plate_no}' already exists."
        )

    vehicle = Vehicle(**vehicle_in.model_dump())
    db.add(vehicle)
    await db.commit()
    await db.refresh(vehicle)
    return vehicle


@router.get("/{vehicle_id}", response_model=VehicleResponse, summary="Get vehicle details by ID")
async def get_vehicle(
    vehicle_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vehicle = await db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with ID '{vehicle_id}' not found."
        )
    return vehicle


@router.put("/{vehicle_id}", response_model=VehicleResponse, summary="Update vehicle details")
async def update_vehicle(
    vehicle_id: str,
    vehicle_in: VehicleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    vehicle = await db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with ID '{vehicle_id}' not found."
        )

    update_data = vehicle_in.model_dump(exclude_unset=True)
    if "plate_no" in update_data and update_data["plate_no"] != vehicle.plate_no:
        res = await db.execute(select(Vehicle).where(Vehicle.plate_no == update_data["plate_no"]))
        existing = res.scalar_one_or_none()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vehicle with plate number '{update_data['plate_no']}' already exists."
            )

    for field, value in update_data.items():
        setattr(vehicle, field, value)

    await db.commit()
    await db.refresh(vehicle)
    return vehicle


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete vehicle")
async def delete_vehicle(
    vehicle_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    vehicle = await db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with ID '{vehicle_id}' not found."
        )

    await db.delete(vehicle)
    await db.commit()
    return None


@router.get("/{vehicle_id}/telemetry", response_model=List[TelemetryResponse], summary="Get telemetry history for a vehicle")
async def get_vehicle_telemetry(
    vehicle_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vehicle = await db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with ID '{vehicle_id}' not found."
        )

    stmt = (
        select(Telemetry)
        .where(Telemetry.vehicle_id == vehicle_id)
        .order_by(Telemetry.timestamp.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/{vehicle_id}/maintenance", response_model=List[MaintenanceResponse], summary="Get maintenance records for a vehicle")
async def get_vehicle_maintenance(
    vehicle_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vehicle = await db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with ID '{vehicle_id}' not found."
        )

    stmt = (
        select(MaintenanceRecord)
        .where(MaintenanceRecord.vehicle_id == vehicle_id)
        .order_by(MaintenanceRecord.maintenance_date.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()
