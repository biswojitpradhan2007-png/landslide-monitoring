"""Machine Learning model loading and inference."""
import logging
import joblib
import numpy as np
from typing import Dict, Tuple, Optional
from datetime import datetime, timedelta
from config import settings

logger = logging.getLogger(__name__)

class MLService:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.load_model()

    def load_model(self):
        """Load the trained model and scaler from disk."""
        try:
            self.model = joblib.load(settings.ml_model_path)
            self.scaler = joblib.load(settings.ml_scaler_path)
            logger.info("ML model and scaler loaded successfully")
        except FileNotFoundError:
            logger.warning(f"Model not found at {settings.ml_model_path}. Using baseline model.")
            self.model = None
            self.scaler = None

    def compute_risk(self, sensor_data: Dict, historical_readings: Optional[list] = None) -> Tuple[float, str]:
        """Compute risk score (0-1) and risk level (low/medium/high)."""
        features = self._engineer_features(sensor_data, historical_readings)
        
        if self.model is None:
            risk_score = self._baseline_risk_computation(sensor_data)
        else:
            try:
                features_scaled = self.scaler.transform([features])
                risk_score = self.model.predict_proba(features_scaled)[0][1]
            except Exception as e:
                logger.error(f"Error in ML inference: {e}. Using baseline.")
                risk_score = self._baseline_risk_computation(sensor_data)
        
        risk_score = max(0.0, min(1.0, float(risk_score)))
        
        if risk_score >= settings.risk_threshold:
            risk_level = "high"
        elif risk_score >= settings.risk_threshold_medium:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        return risk_score, risk_level

    def _engineer_features(self, sensor_data: Dict, historical_readings: Optional[list] = None) -> list:
        """Engineer features from sensor data and historical readings."""
        features = []
        
        features.append(sensor_data.get("soil_moisture", 0))
        features.append(sensor_data.get("rainfall", 0))
        features.append(sensor_data.get("tilt_x", 0))
        features.append(sensor_data.get("tilt_y", 0))
        features.append(sensor_data.get("vibration", 0))
        features.append(sensor_data.get("temperature", 0))
        features.append(sensor_data.get("humidity", 0))
        
        if historical_readings:
            rainfall_readings = [r.get("rainfall", 0) for r in historical_readings]
            soil_moisture_readings = [r.get("soil_moisture", 0) for r in historical_readings]
            tilt_x_readings = [r.get("tilt_x", 0) for r in historical_readings]
            
            rainfall_mean_3 = np.mean(rainfall_readings[-3:]) if len(rainfall_readings) >= 3 else np.mean(rainfall_readings) if rainfall_readings else 0
            features.append(rainfall_mean_3)
            
            rainfall_sum = np.sum(rainfall_readings)
            features.append(rainfall_sum)
            
            if len(soil_moisture_readings) > 1:
                moisture_change = soil_moisture_readings[-1] - soil_moisture_readings[-2]
            else:
                moisture_change = 0
            features.append(moisture_change)
            
            tilt_magnitude = np.sqrt(features[2]**2 + features[3]**2)
            features.append(tilt_magnitude)
        else:
            features.extend([0] * 4)
        
        return features

    def _baseline_risk_computation(self, sensor_data: Dict) -> float:
        """Simple heuristic risk computation if model is not available."""
        risk = 0.0
        
        rainfall = sensor_data.get("rainfall", 0)
        tilt_x = sensor_data.get("tilt_x", 0)
        tilt_y = sensor_data.get("tilt_y", 0)
        soil_moisture = sensor_data.get("soil_moisture", 0)
        vibration = sensor_data.get("vibration", 0)
        
        risk += min(rainfall / 100.0, 1.0) * 0.3
        tilt_magnitude = np.sqrt(tilt_x**2 + tilt_y**2)
        risk += min(tilt_magnitude / 45.0, 1.0) * 0.3
        risk += (soil_moisture / 100.0) * 0.2
        risk += min(vibration / 10.0, 1.0) * 0.1
        
        risk = min(risk, 1.0)
        return risk

ml_service = None

def get_ml_service():
    """Get or create ML service instance."""
    global ml_service
    if ml_service is None:
        ml_service = MLService()
    return ml_service
