import numpy as np
import pandas as pd


VEHICLE_TYPE_MAP = {
    "Small Van": 0,
    "Mini Truck": 1,
    "Medium Truck": 2,
    "Heavy Truck": 3,
    "Container Truck": 4,
    "Electric Fleet": 5,
    "Semi Trailer": 6,
}

BASE_FUEL_CONSUMPTION = {
    "Small Van": 0.08,        # 8L / 100km
    "Mini Truck": 0.12,       # 12L / 100km
    "Medium Truck": 0.20,     # 20L / 100km
    "Heavy Truck": 0.32,      # 32L / 100km
    "Container Truck": 0.38,  # 38L / 100km
    "Electric Fleet": 0.0,    # EV (0 fuel liters)
    "Semi Trailer": 0.42,     # 42L / 100km
}


def generate_eta_dataset(n_samples: int = 1500, random_seed: int = 42) -> pd.DataFrame:
    """
    Generates synthetic dataset for ETA (estimated duration in minutes) model training.
    """
    np.random.seed(random_seed)
    
    distance_km = np.random.uniform(2.0, 500.0, n_samples)
    avg_speed_kmh = np.random.uniform(25.0, 95.0, n_samples)
    vehicle_types = np.random.choice(list(VEHICLE_TYPE_MAP.keys()), n_samples)
    vehicle_codes = np.array([VEHICLE_TYPE_MAP[vt] for vt in vehicle_types])
    traffic_factor = np.random.uniform(1.0, 1.8, n_samples)
    hour_of_day = np.random.randint(0, 24, n_samples)
    weather_factor = np.random.uniform(1.0, 1.4, n_samples)

    # Calculate target duration minutes
    effective_speed = np.maximum(10.0, avg_speed_kmh / (traffic_factor * weather_factor))
    base_duration = (distance_km / effective_speed) * 60.0
    noise = np.random.normal(0, 3.0, n_samples)
    duration_minutes = np.maximum(5.0, base_duration + noise)

    return pd.DataFrame({
        "distance_km": distance_km,
        "avg_speed_kmh": avg_speed_kmh,
        "vehicle_code": vehicle_codes,
        "traffic_factor": traffic_factor,
        "hour_of_day": hour_of_day,
        "weather_factor": weather_factor,
        "duration_minutes": duration_minutes,
    })


def generate_fuel_dataset(n_samples: int = 1500, random_seed: int = 42) -> pd.DataFrame:
    """
    Generates synthetic dataset for Fuel Consumption prediction model training.
    """
    np.random.seed(random_seed)

    distance_km = np.random.uniform(5.0, 600.0, n_samples)
    load_weight_kg = np.random.uniform(100.0, 25000.0, n_samples)
    vehicle_types = np.random.choice(list(VEHICLE_TYPE_MAP.keys()), n_samples)
    vehicle_codes = np.array([VEHICLE_TYPE_MAP[vt] for vt in vehicle_types])
    avg_speed_kmh = np.random.uniform(20.0, 90.0, n_samples)

    base_rates = np.array([BASE_FUEL_CONSUMPTION[vt] for vt in vehicle_types])
    weight_penalty = 1.0 + (load_weight_kg / 30000.0) * 0.45
    speed_efficiency = 1.0 + np.abs(avg_speed_kmh - 60.0) / 150.0

    fuel_liters = distance_km * base_rates * weight_penalty * speed_efficiency
    noise = np.random.normal(0, 1.5, n_samples)
    fuel_liters = np.maximum(0.0, fuel_liters + noise)

    return pd.DataFrame({
        "distance_km": distance_km,
        "load_weight_kg": load_weight_kg,
        "vehicle_code": vehicle_codes,
        "avg_speed_kmh": avg_speed_kmh,
        "fuel_liters": fuel_liters,
    })


def generate_maintenance_dataset(n_samples: int = 1500, random_seed: int = 42) -> pd.DataFrame:
    """
    Generates synthetic dataset for Predictive Maintenance Risk model training.
    """
    np.random.seed(random_seed)

    odometer_km = np.random.uniform(1000.0, 300000.0, n_samples)
    days_since_maintenance = np.random.uniform(1.0, 365.0, n_samples)
    avg_engine_temp = np.random.uniform(75.0, 120.0, n_samples)
    avg_speed_kmh = np.random.uniform(30.0, 100.0, n_samples)

    # Risk score calculation formula
    wear_component = (odometer_km / 300000.0) * 0.4
    time_component = (days_since_maintenance / 365.0) * 0.35
    temp_component = np.maximum(0.0, (avg_engine_temp - 90.0) / 30.0) * 0.25

    raw_risk = wear_component + time_component + temp_component
    noise = np.random.normal(0, 0.05, n_samples)
    risk_score = np.clip(raw_risk + noise, 0.0, 1.0)

    return pd.DataFrame({
        "odometer_km": odometer_km,
        "days_since_maintenance": days_since_maintenance,
        "avg_engine_temp": avg_engine_temp,
        "avg_speed_kmh": avg_speed_kmh,
        "risk_score": risk_score,
    })


def generate_demand_dataset(n_samples: int = 1500, random_seed: int = 42) -> pd.DataFrame:
    """
    Generates synthetic dataset for Order Demand Forecasting model training.
    """
    np.random.seed(random_seed)

    zone_code = np.random.randint(1, 11, n_samples)  # 10 delivery zones
    day_of_week = np.random.randint(0, 7, n_samples)  # 0=Mon, 6=Sun
    hour_of_day = np.random.randint(0, 24, n_samples)

    # Peak multipliers
    is_weekend = np.isin(day_of_week, [5, 6]).astype(float)
    peak_morning = np.exp(-0.5 * ((hour_of_day - 9) / 2.0) ** 2)
    peak_evening = np.exp(-0.5 * ((hour_of_day - 17) / 2.0) ** 2)

    base_demand = (zone_code * 3.5) + (peak_morning * 25.0) + (peak_evening * 30.0)
    weekday_boost = np.where(is_weekend == 0, 15.0, 5.0)
    noise = np.random.normal(0, 4.0, n_samples)

    demand_volume = np.maximum(1, np.round(base_demand + weekday_boost + noise)).astype(int)

    return pd.DataFrame({
        "zone_code": zone_code,
        "day_of_week": day_of_week,
        "hour_of_day": hour_of_day,
        "demand_volume": demand_volume,
    })
