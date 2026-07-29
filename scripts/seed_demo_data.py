import asyncio
import os
import sys
from datetime import datetime, timezone

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from core.security import get_password_hash
from db.base import Base
from db.models.user import User, UserRole
from db.models.vehicle import Vehicle
from db.models.driver import Driver
from db.models.order import Order
from db.models.telemetry import Telemetry
from db.models.maintenance import MaintenanceRecord
from ml.trainer import train_all_models
from rag.service import rag_service

# Fallback to local SQLite database if Postgres isn't running locally
DB_URI = os.getenv("SEED_DATABASE_URL", "sqlite+aiosqlite:///./fleet_dev.db")
demo_engine = create_async_engine(DB_URI, echo=False)
DemoSession = async_sessionmaker(bind=demo_engine, class_=AsyncSession, expire_on_commit=False)


async def seed_data():
    print(f"[1/6] Initializing Database Schema at ({DB_URI})...")
    async with demo_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with DemoSession() as db:
        print("[2/6] Seeding Platform Users...")
        admin = User(
            email="admin@fleet-ai.com",
            hashed_password=get_password_hash("admin123"),
            full_name="Fleet Platform Admin",
            role=UserRole.ADMIN,
            is_active=True
        )
        dispatcher = User(
            email="dispatcher@fleet-ai.com",
            hashed_password=get_password_hash("dispatcher123"),
            full_name="Operations Dispatcher",
            role=UserRole.DISPATCHER,
            is_active=True
        )
        fleet_mgr = User(
            email="manager@fleet-ai.com",
            hashed_password=get_password_hash("manager123"),
            full_name="Chief Fleet Manager",
            role=UserRole.FLEET_MANAGER,
            is_active=True
        )
        db.add_all([admin, dispatcher, fleet_mgr])
        await db.commit()

        print("[3/6] Seeding Fleet Vehicles & Drivers...")
        v1 = Vehicle(id="veh-101", plate_no="TRK-2024-101", type="Heavy Truck", capacity_kg=15000.0, status="IN_TRANSIT", current_lat=37.7749, current_lon=-122.4194)
        v2 = Vehicle(id="veh-204", plate_no="VAN-2024-204", type="Small Van", capacity_kg=3500.0, status="MAINTENANCE", current_lat=37.7833, current_lon=-122.4167)
        v3 = Vehicle(id="veh-305", plate_no="SEMI-2024-305", type="Container Truck", capacity_kg=24000.0, status="IN_TRANSIT", current_lat=37.7650, current_lon=-122.4000)
        v4 = Vehicle(id="veh-402", plate_no="EV-2024-402", type="Electric Fleet", capacity_kg=4500.0, status="AVAILABLE", current_lat=37.7500, current_lon=-122.4300)
        db.add_all([v1, v2, v3, v4])
        await db.commit()

        d1 = Driver(id="drv-101", name="Alex Rivera", license_no="DL-884920", status="AVAILABLE", vehicle_id="veh-101")
        d2 = Driver(id="drv-204", name="Carlos Gomez", license_no="DL-339211", status="AVAILABLE", vehicle_id="veh-204")
        d3 = Driver(id="drv-305", name="David Miller", license_no="DL-772910", status="AVAILABLE", vehicle_id="veh-305")
        db.add_all([d1, d2, d3])
        await db.commit()

        print("[4/6] Seeding Delivery Orders & Telemetry...")
        o1 = Order(id="ord-101", order_code="ORD-2026-101", customer_name="San Francisco Retail Hub", pickup_lat=37.7749, pickup_lon=-122.4194, dropoff_lat=37.7833, dropoff_lon=-122.4167, weight_kg=3500.0, time_window_start=datetime.now(timezone.utc), time_window_end=datetime.now(timezone.utc), status="ASSIGNED")
        o2 = Order(id="ord-102", order_code="ORD-2026-102", customer_name="Oakland Port Logistics", pickup_lat=37.7749, pickup_lon=-122.4194, dropoff_lat=37.8044, dropoff_lon=-122.2712, weight_kg=4200.0, time_window_start=datetime.now(timezone.utc), time_window_end=datetime.now(timezone.utc), status="ASSIGNED")
        db.add_all([o1, o2])

        t1 = Telemetry(vehicle_id="veh-101", lat=37.7749, lon=-122.4194, speed=62.0, engine_temp=94.0, fuel_level=84.0)
        t2 = Telemetry(vehicle_id="veh-204", lat=37.7833, lon=-122.4167, speed=35.0, engine_temp=104.0, fuel_level=42.0)
        db.add_all([t1, t2])

        m1 = MaintenanceRecord(vehicle_id="veh-204", type="REPAIR", cost=450.0, odometer_km=165000.0, description="Engine overheating temperature alert logged at 104C")
        db.add(m1)
        await db.commit()

    print("[5/6] Training Machine Learning Models...")
    train_all_models()

    print("[6/6] Indexing RAG Knowledge Base...")
    rag_service.load_initial_knowledge_base()

    print("[SUCCESS] Demo Data Seed Completed Successfully!")


if __name__ == "__main__":
    asyncio.run(seed_data())
