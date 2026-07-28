from db.base import Base
from db.models.user import User, UserRole
from db.models.vehicle import Vehicle, VehicleStatus, VehicleType, FuelType
from db.models.driver import Driver, DriverStatus
from db.models.order import Order, OrderStatus
from db.models.route import Route, RouteStatus
from db.models.telemetry import Telemetry
from db.models.maintenance import MaintenanceRecord
from db.models.prediction import Prediction
from db.models.agent_run import AgentRun

__all__ = [
    "Base",
    "User",
    "UserRole",
    "Vehicle",
    "VehicleStatus",
    "VehicleType",
    "FuelType",
    "Driver",
    "DriverStatus",
    "Order",
    "OrderStatus",
    "Route",
    "RouteStatus",
    "Telemetry",
    "MaintenanceRecord",
    "Prediction",
    "AgentRun",
]

