import pytest
import uuid
from datetime import datetime, date, time, timezone
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from db.models import (
    Base, Vehicle, VehicleStatus, VehicleType, FuelType,
    Driver, DriverStatus, Order, OrderStatus,
    Route, RouteStatus, Telemetry, MaintenanceRecord,
    Prediction, AgentRun
)

# In-memory SQLite for rapid isolated unit testing
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="module")
def test_db_session():
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


def test_vehicle_creation(test_db_session):
    """
    Test Vehicle ORM model creation and querying.
    """
    v = Vehicle(
        id=str(uuid.uuid4()),
        plate_no="TEST-001",
        type=VehicleType.ELECTRIC_FLEET.value,
        capacity_kg=5000.0,
        fuel_type=FuelType.ELECTRIC.value,
        status=VehicleStatus.AVAILABLE.value,
        current_lat=40.7128,
        current_lon=-74.0060
    )
    test_db_session.add(v)
    test_db_session.commit()

    saved = test_db_session.execute(select(Vehicle).where(Vehicle.plate_no == "TEST-001")).scalar_one()
    assert saved.capacity_kg == 5000.0
    assert saved.type == "Electric Fleet"
    assert saved.status == "AVAILABLE"


def test_driver_vehicle_relationship(test_db_session):
    """
    Test Driver-Vehicle Foreign Key relationship.
    """
    v = Vehicle(
        id=str(uuid.uuid4()),
        plate_no="TEST-002",
        type=VehicleType.SMALL_VAN.value,
        capacity_kg=1500.0,
        fuel_type=FuelType.DIESEL.value
    )
    d = Driver(
        id=str(uuid.uuid4()),
        name="Alex Mercer",
        license_no="DL-TEST-999",
        vehicle_id=v.id,
        status=DriverStatus.AVAILABLE.value
    )
    test_db_session.add_all([v, d])
    test_db_session.commit()

    saved_driver = test_db_session.execute(select(Driver).where(Driver.license_no == "DL-TEST-999")).scalar_one()
    assert saved_driver.vehicle.plate_no == "TEST-002"


def test_order_creation_and_status(test_db_session):
    """
    Test Order model fields and status filters.
    """
    o = Order(
        id=str(uuid.uuid4()),
        order_code="ORD-TEST-100",
        customer_name="Test Client",
        pickup_lat=40.7128,
        pickup_lon=-74.0060,
        dropoff_lat=40.7306,
        dropoff_lon=-73.9352,
        weight_kg=450.0,
        time_window_start=datetime.now(timezone.utc),
        time_window_end=datetime.now(timezone.utc),
        status=OrderStatus.PENDING.value
    )
    test_db_session.add(o)
    test_db_session.commit()


    saved_order = test_db_session.execute(select(Order).where(Order.order_code == "ORD-TEST-100")).scalar_one()
    assert saved_order.weight_kg == 450.0
    assert saved_order.status == "PENDING"


def test_prediction_json_storage(test_db_session):
    """
    Test Prediction ORM model with JSON data payload.
    """
    p = Prediction(
        id=str(uuid.uuid4()),
        model_name="fuel_consumption",
        entity_id=str(uuid.uuid4()),
        entity_type="vehicle",
        prediction_json={"predicted_liters": 42.5, "efficiency_score": 92.0},
        confidence=0.91,
        mlflow_run_id="run-test-123"
    )
    test_db_session.add(p)
    test_db_session.commit()

    saved_p = test_db_session.execute(select(Prediction).where(Prediction.mlflow_run_id == "run-test-123")).scalar_one()
    assert saved_p.prediction_json["predicted_liters"] == 42.5
    assert saved_p.confidence == 0.91


def test_agent_run_logging(test_db_session):
    """
    Test AgentRun model execution logging.
    """
    ar = AgentRun(
        id=str(uuid.uuid4()),
        session_id="session-test-88",
        agent_name="RouteAgent",
        input_text="Optimize route for Order ORD-TEST-100",
        output_text="Route optimized successfully",
        execution_time_sec=0.85
    )
    test_db_session.add(ar)
    test_db_session.commit()

    saved_ar = test_db_session.execute(select(AgentRun).where(AgentRun.session_id == "session-test-88")).scalar_one()
    assert saved_ar.agent_name == "RouteAgent"
    assert saved_ar.execution_time_sec == 0.85
