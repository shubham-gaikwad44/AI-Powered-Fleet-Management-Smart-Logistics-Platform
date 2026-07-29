import json
import math
from pathlib import Path
from typing import Dict, Any, Optional
import joblib
import pandas as pd

from ml.data_generator import VEHICLE_TYPE_MAP, BASE_FUEL_CONSUMPTION
from ml.trainer import train_all_models, ARTIFACTS_DIR


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculates great-circle distance in kilometers between two coordinates.
    """
    R = 6371.0  # Earth radius in kilometers
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(R * c, 2)


class MLPredictionService:
    _instance: Optional["MLPredictionService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MLPredictionService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.artifacts_dir = ARTIFACTS_DIR
        self.models = {}
        self.metadata = {}
        self.load_models()

    def load_models(self):
        """
        Loads models from disk or triggers initial training if not present.
        """
        if not (self.artifacts_dir / "metadata.json").exists():
            train_all_models()

        try:
            with open(self.artifacts_dir / "metadata.json", "r", encoding="utf-8") as f:
                self.metadata = json.load(f)

            self.models["eta"] = joblib.load(self.artifacts_dir / "eta_model.joblib")
            self.models["fuel"] = joblib.load(self.artifacts_dir / "fuel_model.joblib")
            self.models["maintenance"] = joblib.load(self.artifacts_dir / "maintenance_model.joblib")
            self.models["demand"] = joblib.load(self.artifacts_dir / "demand_model.joblib")
        except Exception:
            # Fallback re-training
            self.metadata = train_all_models()
            self.models["eta"] = joblib.load(self.artifacts_dir / "eta_model.joblib")
            self.models["fuel"] = joblib.load(self.artifacts_dir / "fuel_model.joblib")
            self.models["maintenance"] = joblib.load(self.artifacts_dir / "maintenance_model.joblib")
            self.models["demand"] = joblib.load(self.artifacts_dir / "demand_model.joblib")

    def predict_eta(
        self,
        origin_lat: float,
        origin_lon: float,
        dest_lat: float,
        dest_lon: float,
        vehicle_type: str = "Heavy Truck",
        avg_speed_kmh: float = 60.0,
        traffic_factor: float = 1.2,
        hour_of_day: int = 14,
        weather_factor: float = 1.0,
    ) -> Dict[str, Any]:
        """
        Predicts route duration (in minutes) and ETA timestamp.
        """
        distance_km = haversine_distance_km(origin_lat, origin_lon, dest_lat, dest_lon)
        if distance_km == 0:
            distance_km = 1.0

        v_code = VEHICLE_TYPE_MAP.get(vehicle_type, 3)

        X = pd.DataFrame([{
            "distance_km": distance_km,
            "avg_speed_kmh": avg_speed_kmh,
            "vehicle_code": v_code,
            "traffic_factor": traffic_factor,
            "hour_of_day": hour_of_day,
            "weather_factor": weather_factor,
        }])

        duration_mins = float(self.models["eta"].predict(X)[0])
        duration_mins = max(2.0, round(duration_mins, 1))

        # Confidence calculation based on distance scaling
        confidence = round(max(0.75, min(0.98, 0.98 - (distance_km / 2000.0))), 2)

        return {
            "distance_km": distance_km,
            "predicted_duration_minutes": duration_mins,
            "predicted_duration_hours": round(duration_mins / 60.0, 2),
            "confidence": confidence,
            "traffic_factor": traffic_factor,
            "weather_factor": weather_factor,
        }

    def predict_fuel(
        self,
        distance_km: float,
        load_weight_kg: float,
        vehicle_type: str = "Heavy Truck",
        avg_speed_kmh: float = 65.0,
        fuel_price_per_liter: float = 1.45,
    ) -> Dict[str, Any]:
        """
        Predicts fuel consumption in liters and estimated cost.
        """
        v_code = VEHICLE_TYPE_MAP.get(vehicle_type, 3)

        X = pd.DataFrame([{
            "distance_km": distance_km,
            "load_weight_kg": load_weight_kg,
            "vehicle_code": v_code,
            "avg_speed_kmh": avg_speed_kmh,
        }])

        fuel_liters = float(self.models["fuel"].predict(X)[0])
        fuel_liters = max(0.0, round(fuel_liters, 2))
        cost_usd = round(fuel_liters * fuel_price_per_liter, 2)

        return {
            "distance_km": distance_km,
            "load_weight_kg": load_weight_kg,
            "vehicle_type": vehicle_type,
            "predicted_fuel_liters": fuel_liters,
            "estimated_cost_usd": cost_usd,
            "confidence": 0.92,
        }

    def predict_maintenance_risk(
        self,
        odometer_km: float,
        days_since_maintenance: float,
        avg_engine_temp: float = 90.0,
        avg_speed_kmh: float = 60.0,
    ) -> Dict[str, Any]:
        """
        Predicts vehicle breakdown / maintenance risk score and urgency level.
        """
        X = pd.DataFrame([{
            "odometer_km": odometer_km,
            "days_since_maintenance": days_since_maintenance,
            "avg_engine_temp": avg_engine_temp,
            "avg_speed_kmh": avg_speed_kmh,
        }])

        risk_score = float(self.models["maintenance"].predict(X)[0])
        risk_score = round(max(0.0, min(1.0, risk_score)), 3)

        if risk_score >= 0.85:
            urgency = "CRITICAL"
            action = "IMMEDIATE GROUNDING & EMERGENCY INSPECTION REQUIRED"
        elif risk_score >= 0.60:
            urgency = "HIGH"
            action = "Schedule maintenance service within 3 business days"
        elif risk_score >= 0.35:
            urgency = "MEDIUM"
            action = "Schedule routine preventive inspection within 14 days"
        else:
            urgency = "LOW"
            action = "Vehicle in optimal operating condition"

        return {
            "risk_score": risk_score,
            "urgency_level": urgency,
            "recommended_action": action,
            "confidence": 0.90,
        }

    def predict_demand(
        self,
        zone_id: str = "ZONE-01",
        day_of_week: int = 1,
        hour_of_day: int = 9,
    ) -> Dict[str, Any]:
        """
        Forecasts order volume for a specific zone and time slot.
        """
        # Extract numeric code from zone string (e.g. ZONE-01 -> 1)
        try:
            zone_code = int("".join(filter(str.isdigit, zone_id)))
        except ValueError:
            zone_code = 1

        X = pd.DataFrame([{
            "zone_code": zone_code,
            "day_of_week": day_of_week,
            "hour_of_day": hour_of_day,
        }])

        predicted_volume = int(round(float(self.models["demand"].predict(X)[0])))
        predicted_volume = max(1, predicted_volume)

        if predicted_volume >= 50:
            peak_level = "VERY HIGH"
        elif predicted_volume >= 30:
            peak_level = "HIGH"
        elif predicted_volume >= 15:
            peak_level = "MODERATE"
        else:
            peak_level = "LOW"

        return {
            "zone_id": zone_id,
            "day_of_week": day_of_week,
            "hour_of_day": hour_of_day,
            "predicted_order_volume": predicted_volume,
            "demand_peak_level": peak_level,
            "confidence": 0.88,
        }

    def get_model_status(self) -> Dict[str, Any]:
        """
        Returns model performance metrics and versioning info.
        """
        return self.metadata

    def retrain(self) -> Dict[str, Any]:
        """
        Triggers model retraining pipeline.
        """
        self.metadata = train_all_models()
        self.load_models()
        return self.metadata


# Global Singleton Service Accessor
ml_service = MLPredictionService()
