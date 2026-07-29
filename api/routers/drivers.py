from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from db.models.driver import Driver
from db.models.vehicle import Vehicle
from api.schemas.driver import DriverCreate, DriverUpdate, DriverResponse, DriverVehicleAssign

router = APIRouter(prefix="/drivers", tags=["Drivers"])


@router.get("", response_model=List[DriverResponse], summary="List drivers with optional filtering")
async def list_drivers(
    status: Optional[str] = Query(None, description="Filter by driver status (AVAILABLE, ON_DUTY, OFF_DUTY)"),
    search: Optional[str] = Query(None, description="Search by driver name or license number"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Driver)
    if status:
        stmt = stmt.where(Driver.status == status)
    if search:
        stmt = stmt.where(
            or_(
                Driver.name.ilike(f"%{search}%"),
                Driver.license_no.ilike(f"%{search}%")
            )
        )

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("", response_model=DriverResponse, status_code=status.HTTP_201_CREATED, summary="Register a new driver")
async def create_driver(
    driver_in: DriverCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DISPATCHER)),
):
    res = await db.execute(select(Driver).where(Driver.license_no == driver_in.license_no))
    existing = res.scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Driver with license number '{driver_in.license_no}' already exists."
        )

    if driver_in.vehicle_id:
        vehicle = await db.get(Vehicle, driver_in.vehicle_id)
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle with ID '{driver_in.vehicle_id}' not found."
            )

    driver = Driver(**driver_in.model_dump())
    db.add(driver)
    await db.commit()
    await db.refresh(driver)
    return driver


@router.get("/{driver_id}", response_model=DriverResponse, summary="Get driver details by ID")
async def get_driver(
    driver_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    driver = await db.get(Driver, driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Driver with ID '{driver_id}' not found."
        )
    return driver


@router.put("/{driver_id}", response_model=DriverResponse, summary="Update driver details")
async def update_driver(
    driver_id: str,
    driver_in: DriverUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DISPATCHER)),
):
    driver = await db.get(Driver, driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Driver with ID '{driver_id}' not found."
        )

    update_data = driver_in.model_dump(exclude_unset=True)

    if "license_no" in update_data and update_data["license_no"] != driver.license_no:
        res = await db.execute(select(Driver).where(Driver.license_no == update_data["license_no"]))
        existing = res.scalar_one_or_none()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Driver with license number '{update_data['license_no']}' already exists."
            )

    if "vehicle_id" in update_data and update_data["vehicle_id"] is not None:
        vehicle = await db.get(Vehicle, update_data["vehicle_id"])
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle with ID '{update_data['vehicle_id']}' not found."
            )

    for field, value in update_data.items():
        setattr(driver, field, value)

    await db.commit()
    await db.refresh(driver)
    return driver


@router.post("/{driver_id}/assign", response_model=DriverResponse, summary="Assign or unassign driver to a vehicle")
async def assign_vehicle(
    driver_id: str,
    assignment: DriverVehicleAssign,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DISPATCHER)),
):
    driver = await db.get(Driver, driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Driver with ID '{driver_id}' not found."
        )

    if assignment.vehicle_id is not None:
        vehicle = await db.get(Vehicle, assignment.vehicle_id)
        if not vehicle:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vehicle with ID '{assignment.vehicle_id}' not found."
            )

    driver.vehicle_id = assignment.vehicle_id
    await db.commit()
    await db.refresh(driver)
    return driver


@router.delete("/{driver_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete driver")
async def delete_driver(
    driver_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER)),
):
    driver = await db.get(Driver, driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Driver with ID '{driver_id}' not found."
        )

    await db.delete(driver)
    await db.commit()
    return None
