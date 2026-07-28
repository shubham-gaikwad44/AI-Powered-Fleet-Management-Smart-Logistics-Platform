import random
import uuid
from datetime import datetime, timedelta, date, time, timezone
from sqlalchemy.orm import Session

from db.session import sync_engine
from db.models import (
    Base, User, UserRole, Vehicle, VehicleStatus, VehicleType, FuelType,
    Driver, DriverStatus, Order, OrderStatus,
    Route, RouteStatus, Telemetry, MaintenanceRecord,
    Prediction, AgentRun
)
from core.security import get_password_hash
from api.logging_config import logger


def seed_database(session: Session):
    """
    Populates database with realistic production seed data across all tables.
    """
    logger.info("starting_database_seeding")

    # 0. Seed Users
    admin_user = User(
        id=str(uuid.uuid4()),
        email="admin@fleet-ai.com",
        hashed_password=get_password_hash("AdminPass123!"),
        full_name="System Administrator",
        role=UserRole.ADMIN.value,
        is_active=True
    )
    dispatcher_user = User(
        id=str(uuid.uuid4()),
        email="dispatcher@fleet-ai.com",
        hashed_password=get_password_hash("DispatchPass123!"),
        full_name="Lead Dispatcher",
        role=UserRole.DISPATCHER.value,
        is_active=True
    )
    session.add_all([admin_user, dispatcher_user])
    session.flush()


    # 1. Vehicles (All 7 categories)
    vehicles_data = [
        {"plate_no": "VAN-101", "type": VehicleType.SMALL_VAN.value, "capacity_kg": 1200.0, "fuel_type": FuelType.DIESEL.value, "status": VehicleStatus.IN_TRANSIT.value, "lat": 40.7128, "lon": -74.0060},
        {"plate_no": "MINI-201", "type": VehicleType.MINI_TRUCK.value, "capacity_kg": 3500.0, "fuel_type": FuelType.GASOLINE.value, "status": VehicleStatus.AVAILABLE.value, "lat": 40.7306, "lon": -73.9352},
        {"plate_no": "MED-301", "type": VehicleType.MEDIUM_TRUCK.value, "capacity_kg": 8000.0, "fuel_type": FuelType.DIESEL.value, "status": VehicleStatus.IN_TRANSIT.value, "lat": 40.7589, "lon": -73.9851},
        {"plate_no": "HEAVY-401", "type": VehicleType.HEAVY_TRUCK.value, "capacity_kg": 18000.0, "fuel_type": FuelType.DIESEL.value, "status": VehicleStatus.MAINTENANCE.value, "lat": 40.7061, "lon": -74.0087},
        {"plate_no": "CONT-501", "type": VehicleType.CONTAINER_TRUCK.value, "capacity_kg": 25000.0, "fuel_type": FuelType.DIESEL.value, "status": VehicleStatus.IN_TRANSIT.value, "lat": 40.7484, "lon": -73.9857},
        {"plate_no": "E-601", "type": VehicleType.ELECTRIC_FLEET.value, "capacity_kg": 22000.0, "fuel_type": FuelType.ELECTRIC.value, "status": VehicleStatus.AVAILABLE.value, "lat": 40.7200, "lon": -74.0100},
        {"plate_no": "SEMI-701", "type": VehicleType.SEMI_TRAILER.value, "capacity_kg": 28000.0, "fuel_type": FuelType.HYBRID.value, "status": VehicleStatus.IN_TRANSIT.value, "lat": 40.7600, "lon": -73.9700},
    ]

    vehicles = []
    for v_info in vehicles_data:
        v = Vehicle(
            id=str(uuid.uuid4()),
            plate_no=v_info["plate_no"],
            type=v_info["type"],
            capacity_kg=v_info["capacity_kg"],
            fuel_type=v_info["fuel_type"],
            status=v_info["status"],
            current_lat=v_info["lat"],
            current_lon=v_info["lon"],
            last_maintenance_at=datetime.now(timezone.utc) - timedelta(days=random.randint(5, 45))
        )
        session.add(v)
        vehicles.append(v)

    session.flush()

    # 2. Drivers
    drivers_data = [
        {"name": "John Doe", "license": "DL-908123", "vehicle": vehicles[0]},
        {"name": "Sarah Smith", "license": "DL-441290", "vehicle": vehicles[1]},
        {"name": "Michael Brown", "license": "DL-119284", "vehicle": vehicles[2]},
        {"name": "David Wilson", "license": "DL-882319", "vehicle": vehicles[3]},
        {"name": "Elena Rostova", "license": "DL-773410", "vehicle": vehicles[4]},
        {"name": "Carlos Gomez", "license": "DL-552194", "vehicle": vehicles[5]},
        {"name": "James Taylor", "license": "DL-338291", "vehicle": vehicles[6]},
    ]

    drivers = []
    for d_info in drivers_data:
        d = Driver(
            id=str(uuid.uuid4()),
            name=d_info["name"],
            license_no=d_info["license"],
            vehicle_id=d_info["vehicle"].id,
            shift_start=time(8, 0),
            shift_end=time(17, 0),
            status=DriverStatus.ON_DUTY.value
        )
        session.add(d)
        drivers.append(d)

    session.flush()

    # 3. Orders
    now = datetime.now(timezone.utc)
    orders_data = [
        {"code": "ORD-5410", "cust": "Acme Corp", "lat1": 40.7128, "lon1": -74.0060, "lat2": 40.7306, "lon2": -73.9352, "weight": 850.0, "status": OrderStatus.IN_TRANSIT.value},
        {"code": "ORD-5411", "cust": "Global Trade", "lat1": 40.7589, "lon1": -73.9851, "lat2": 40.7829, "lon2": -73.9654, "weight": 2400.0, "status": OrderStatus.ASSIGNED.value},
        {"code": "ORD-5412", "cust": "Nexus Logistics", "lat1": 40.7061, "lon1": -74.0087, "lat2": 40.7484, "lon2": -73.9857, "weight": 14000.0, "status": OrderStatus.PENDING.value},
        {"code": "ORD-5413", "cust": "Starlight Retail", "lat1": 40.7200, "lon1": -74.0100, "lat2": 40.7600, "lon2": -73.9700, "weight": 520.0, "status": OrderStatus.DELIVERED.value},
        {"code": "ORD-5414", "cust": "Apex Industrial", "lat1": 40.7300, "lon1": -73.9400, "lat2": 40.7100, "lon2": -74.0000, "weight": 9800.0, "status": OrderStatus.DELAYED.value},
    ]

    orders = []
    for o_info in orders_data:
        o = Order(
            id=str(uuid.uuid4()),
            order_code=o_info["code"],
            customer_name=o_info["cust"],
            pickup_lat=o_info["lat1"],
            pickup_lon=o_info["lon1"],
            dropoff_lat=o_info["lat2"],
            dropoff_lon=o_info["lon2"],
            weight_kg=o_info["weight"],
            time_window_start=now - timedelta(hours=1),
            time_window_end=now + timedelta(hours=4),
            status=o_info["status"]
        )
        session.add(o)
        orders.append(o)

    session.flush()

    # 4. Routes
    route1 = Route(
        id=str(uuid.uuid4()),
        vehicle_id=vehicles[0].id,
        driver_id=drivers[0].id,
        route_date=date.today(),
        sequence_json=[
            {"waypoint": 1, "order_code": "ORD-5410", "lat": 40.7128, "lon": -74.0060, "action": "PICKUP"},
            {"waypoint": 2, "order_code": "ORD-5410", "lat": 40.7306, "lon": -73.9352, "action": "DROPOFF"}
        ],
        total_distance_km=14.8,
        total_duration_min=32.5,
        optimizer_run_id="OR-RUN-2026-001",
        status=RouteStatus.ACTIVE.value
    )
    session.add(route1)
    session.flush()

    # 5. Telemetry
    for i in range(10):
        t = Telemetry(
            id=str(uuid.uuid4()),
            vehicle_id=vehicles[0].id,
            timestamp=now - timedelta(minutes=i * 5),
            lat=40.7128 + (i * 0.001),
            lon=-74.0060 + (i * 0.001),
            speed=random.uniform(30.0, 55.0),
            fuel_level=random.uniform(65.0, 85.0),
            engine_temp=random.uniform(85.0, 95.0)
        )
        session.add(t)

    # 6. Maintenance Records
    m1 = MaintenanceRecord(
        id=str(uuid.uuid4()),
        vehicle_id=vehicles[3].id,
        maintenance_date=now - timedelta(days=2),
        type="PREVENTIVE",
        description="Brake pad inspection and engine oil renewal",
        cost=450.00,
        odometer_km=124500.0
    )
    session.add(m1)

    # 7. Predictions
    pred1 = Prediction(
        id=str(uuid.uuid4()),
        model_name="eta",
        entity_id=orders[0].id,
        entity_type="order",
        prediction_json={"predicted_duration_min": 28.4, "delay_probability": 0.08},
        confidence=0.94,
        mlflow_run_id="mlflow-run-eta-v1-889"
    )
    session.add(pred1)

    # 8. Agent Runs
    agent1 = AgentRun(
        id=str(uuid.uuid4()),
        session_id="sess-90812",
        agent_name="OperationsManagerAgent",
        input_text="Plan today's deliveries for NYC North Zone",
        output_text="Assigned Order ORD-5410 to Vehicle VAN-101. Route distance 14.8 km.",
        tool_calls_json=[{"tool": "VRP_Optimizer", "args": {"orders_count": 1}}],
        execution_time_sec=1.42
    )
    session.add(agent1)

    session.commit()
    logger.info("database_seeding_completed_successfully")


if __name__ == "__main__":
    try:
        Base.metadata.create_all(bind=sync_engine)
        with Session(sync_engine) as session:
            seed_database(session)
    except Exception as e:
        logger.warning("postgres_unavailable_falling_back_to_sqlite", error=str(e))
        from sqlalchemy import create_engine
        fallback_engine = create_engine("sqlite:///fleet_dev.db")
        Base.metadata.drop_all(bind=fallback_engine)
        Base.metadata.create_all(bind=fallback_engine)
        with Session(fallback_engine) as session:
            seed_database(session)


