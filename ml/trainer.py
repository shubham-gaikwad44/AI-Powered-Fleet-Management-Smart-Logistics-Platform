import os
import json
from datetime import datetime, timezone
from pathlib import Path
import joblib
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from ml.data_generator import (
    generate_eta_dataset,
    generate_fuel_dataset,
    generate_maintenance_dataset,
    generate_demand_dataset,
)

ARTIFACTS_DIR = Path(__file__).parent / "artifacts"


def train_all_models() -> dict:
    """
    Trains and serializes all 4 fleet machine learning models:
    - ETA Prediction Model
    - Fuel Consumption Model
    - Predictive Maintenance Risk Model
    - Order Demand Forecast Model

    Returns metadata dictionary containing performance metrics.
    """
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    metadata = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "models": {},
    }

    # 1. Train ETA Prediction Model
    df_eta = generate_eta_dataset()
    X_eta = df_eta[["distance_km", "avg_speed_kmh", "vehicle_code", "traffic_factor", "hour_of_day", "weather_factor"]]
    y_eta = df_eta["duration_minutes"]
    X_train, X_test, y_train, y_test = train_test_split(X_eta, y_eta, test_size=0.2, random_state=42)

    eta_model = HistGradientBoostingRegressor(random_state=42)
    eta_model.fit(X_train, y_train)
    y_pred_eta = eta_model.predict(X_test)

    joblib.dump(eta_model, ARTIFACTS_DIR / "eta_model.joblib")
    metadata["models"]["eta"] = {
        "version": "v1.0.0",
        "algorithm": "HistGradientBoostingRegressor",
        "r2_score": round(float(r2_score(y_test, y_pred_eta)), 4),
        "rmse": round(float(mean_squared_error(y_test, y_pred_eta) ** 0.5), 4),
        "features": list(X_eta.columns),
    }

    # 2. Train Fuel Consumption Model
    df_fuel = generate_fuel_dataset()
    X_fuel = df_fuel[["distance_km", "load_weight_kg", "vehicle_code", "avg_speed_kmh"]]
    y_fuel = df_fuel["fuel_liters"]
    X_train, X_test, y_train, y_test = train_test_split(X_fuel, y_fuel, test_size=0.2, random_state=42)

    fuel_model = HistGradientBoostingRegressor(random_state=42)
    fuel_model.fit(X_train, y_train)
    y_pred_fuel = fuel_model.predict(X_test)

    joblib.dump(fuel_model, ARTIFACTS_DIR / "fuel_model.joblib")
    metadata["models"]["fuel"] = {
        "version": "v1.0.0",
        "algorithm": "HistGradientBoostingRegressor",
        "r2_score": round(float(r2_score(y_test, y_pred_fuel)), 4),
        "rmse": round(float(mean_squared_error(y_test, y_pred_fuel) ** 0.5), 4),
        "features": list(X_fuel.columns),
    }

    # 3. Train Maintenance Risk Model
    df_maint = generate_maintenance_dataset()
    X_maint = df_maint[["odometer_km", "days_since_maintenance", "avg_engine_temp", "avg_speed_kmh"]]
    y_maint = df_maint["risk_score"]
    X_train, X_test, y_train, y_test = train_test_split(X_maint, y_maint, test_size=0.2, random_state=42)

    maint_model = RandomForestRegressor(n_estimators=100, random_state=42)
    maint_model.fit(X_train, y_train)
    y_pred_maint = maint_model.predict(X_test)

    joblib.dump(maint_model, ARTIFACTS_DIR / "maintenance_model.joblib")
    metadata["models"]["maintenance"] = {
        "version": "v1.0.0",
        "algorithm": "RandomForestRegressor",
        "r2_score": round(float(r2_score(y_test, y_pred_maint)), 4),
        "rmse": round(float(mean_squared_error(y_test, y_pred_maint) ** 0.5), 4),
        "features": list(X_maint.columns),
    }

    # 4. Train Order Demand Forecast Model
    df_demand = generate_demand_dataset()
    X_demand = df_demand[["zone_code", "day_of_week", "hour_of_day"]]
    y_demand = df_demand["demand_volume"]
    X_train, X_test, y_train, y_test = train_test_split(X_demand, y_demand, test_size=0.2, random_state=42)

    demand_model = RandomForestRegressor(n_estimators=100, random_state=42)
    demand_model.fit(X_train, y_train)
    y_pred_demand = demand_model.predict(X_test)

    joblib.dump(demand_model, ARTIFACTS_DIR / "demand_model.joblib")
    metadata["models"]["demand"] = {
        "version": "v1.0.0",
        "algorithm": "RandomForestRegressor",
        "r2_score": round(float(r2_score(y_test, y_pred_demand)), 4),
        "rmse": round(float(mean_squared_error(y_test, y_pred_demand) ** 0.5), 4),
        "features": list(X_demand.columns),
    }

    # Save metadata JSON
    with open(ARTIFACTS_DIR / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    return metadata


if __name__ == "__main__":
    meta = train_all_models()
    print("Models trained successfully!")
    print(json.dumps(meta, indent=2))
