from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from db.models.route import Route
from db.models.vehicle import Vehicle
from db.models.driver import Driver
from api.schemas.route import RouteCreate, RouteUpdate, RouteResponse

router = APIRouter(prefix="/routes", tags=["Routes"])


@router.get("", response_model=List[RouteResponse], summary="List routes with optional filtering")
async def list_routes(
    vehicle_id: Optional[str] = Query(None, description="Filter by vehicle ID"),
    driver_id: Optional[str] = Query(None, description="Filter by driver ID"),
    status: Optional[str] = Query(None, description="Filter by route status (PLANNED, ACTIVE, COMPLETED, CANCELLED)"),
    route_date: Optional[date] = Query(None, description="Filter by route date"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Route)
    if vehicle_id:
        stmt = stmt.where(Route.vehicle_id == vehicle_id)
    if driver_id:
        stmt = stmt.where(Route.driver_id == driver_id)
    if status:
        stmt = stmt.where(Route.status == status)
    if route_date:
        stmt = stmt.where(Route.route_date == route_date)

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("", response_model=RouteResponse, status_code=status.HTTP_201_CREATED, summary="Create a new route")
async def create_route(
    route_in: RouteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DISPATCHER)),
):
    vehicle = await db.get(Vehicle, route_in.vehicle_id)
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with ID '{route_in.vehicle_id}' not found."
        )

    if route_in.driver_id:
        driver = await db.get(Driver, route_in.driver_id)
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Driver with ID '{route_in.driver_id}' not found."
            )

    route = Route(**route_in.model_dump())
    db.add(route)
    await db.commit()
    await db.refresh(route)
    return route


@router.get("/{route_id}", response_model=RouteResponse, summary="Get route details by ID")
async def get_route(
    route_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    route = await db.get(Route, route_id)
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Route with ID '{route_id}' not found."
        )
    return route


@router.put("/{route_id}", response_model=RouteResponse, summary="Update route details")
async def update_route(
    route_id: str,
    route_in: RouteUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DISPATCHER)),
):
    route = await db.get(Route, route_id)
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Route with ID '{route_id}' not found."
        )

    update_data = route_in.model_dump(exclude_unset=True)

    if "driver_id" in update_data and update_data["driver_id"] is not None:
        driver = await db.get(Driver, update_data["driver_id"])
        if not driver:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Driver with ID '{update_data['driver_id']}' not found."
            )

    for field, value in update_data.items():
        setattr(route, field, value)

    await db.commit()
    await db.refresh(route)
    return route


@router.delete("/{route_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete route")
async def delete_route(
    route_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DISPATCHER)),
):
    route = await db.get(Route, route_id)
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Route with ID '{route_id}' not found."
        )

    await db.delete(route)
    await db.commit()
    return None
