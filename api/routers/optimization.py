from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from db.models.route import Route
from db.models.vehicle import Vehicle
from db.models.order import Order
from optimization.service import optimization_service
from api.schemas.optimization import (
    OptimizationRequest,
    OptimizationResponse,
)
from api.schemas.route import RouteResponse

router = APIRouter(prefix="/optimization", tags=["Optimization & Routing"])


@router.post("/solve", response_model=OptimizationResponse, summary="Solve VRPTW Route Optimization problem")
async def solve_optimization_endpoint(
    req: OptimizationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.FLEET_MANAGER, UserRole.DISPATCHER)),
):
    vehicles_input = [v.model_dump() for v in req.vehicles]
    orders_input = [o.model_dump() for o in req.orders]

    res = optimization_service.run_optimization(
        depot_lat=req.depot_lat,
        depot_lon=req.depot_lon,
        vehicles=vehicles_input,
        orders=orders_input,
        avg_speed_kmh=req.avg_speed_kmh,
        time_limit_sec=req.time_limit_sec,
    )

    created_routes_count = 0

    # Persist optimized routes to PostgreSQL database if requested
    if req.persist_to_db and res["status"] != "INFEASIBLE" and res["routes"]:
        for route_assign in res["routes"]:
            v_id = route_assign["vehicle_id"]
            
            # Verify vehicle exists in database, or grab first vehicle if ID was synthetic
            v_obj = await db.get(Vehicle, v_id)
            if not v_obj:
                v_res = await db.execute(select(Vehicle))
                v_obj = v_res.scalars().first()
                if v_obj:
                    v_id = v_obj.id
                else:
                    # Create temporary vehicle for route persistence
                    v_obj = Vehicle(
                        id=v_id,
                        plate_no=route_assign.get("vehicle_plate") or f"OPT-{v_id[:8]}",
                        type=route_assign.get("vehicle_type") or "Heavy Truck",
                        capacity_kg=15000.0,
                        status="AVAILABLE"
                    )
                    db.add(v_obj)
                    await db.flush()

            route_record = Route(
                vehicle_id=v_id,
                route_date=date.today(),
                sequence_json=route_assign["stops"],
                total_distance_km=route_assign["total_distance_km"],
                total_duration_min=route_assign["total_duration_min"],
                optimizer_run_id=res["optimizer_run_id"],
                status="PLANNED"
            )
            db.add(route_record)
            created_routes_count += 1

        await db.commit()

    res["created_routes_in_db"] = created_routes_count
    return res


@router.get("/runs", response_model=List[str], summary="List distinct optimizer run IDs")
async def list_optimization_runs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Route.optimizer_run_id).where(Route.optimizer_run_id.isnot(None)).distinct()
    result = await db.execute(stmt)
    return [run for run in result.scalars().all() if run]


@router.get("/runs/{run_id}", response_model=List[RouteResponse], summary="Fetch routes created by an optimizer run ID")
async def get_optimization_run_routes(
    run_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Route).where(Route.optimizer_run_id == run_id)
    result = await db.execute(stmt)
    routes = result.scalars().all()
    if not routes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No routes found for optimizer run ID '{run_id}'."
        )
    return routes
