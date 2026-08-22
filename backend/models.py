from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class SensorReadingRequest(BaseModel):
    """Schema for incoming sensor data from ESP32."""
    node_id: str
    timestamp: datetime
    soil_moisture: float
    rainfall: float
    tilt_x: float
    tilt_y: float
    vibration: float
    temperature: float
    humidity: float
    gps_lat: Optional[float] = None
    gps_lon: Optional[float] = None

class SensorReadingResponse(BaseModel):
    """Response after processing sensor data."""
    node_id: str
    timestamp: datetime
    risk_score: float
    risk_level: str
    message: str

class NodeInfo(BaseModel):
    """Node information for GET /nodes."""
    node_id: str
    location_name: str
    gps_lat: float
    gps_lon: float
    status: str
    latest_reading: Optional[SensorReadingRequest] = None
    latest_risk_level: str
    latest_risk_score: float
    last_update: datetime

class RiskSummary(BaseModel):
    """Current risk status per node."""
    node_id: str
    risk_level: str
    risk_score: float
    latest_reading_time: datetime
    latest_soil_moisture: float
    latest_rainfall: float
    latest_tilt_x: float
    latest_tilt_y: float

class AlertRecord(BaseModel):
    """Alert record for GET /alerts."""
    alert_id: str = Field(default_factory=lambda: None)
    node_id: str
    timestamp: datetime
    risk_score: float
    risk_level: str
    message: str
    sent_channels: List[str]

class NodeCreate(BaseModel):
    """Create/update node."""
    node_id: str
    location_name: str
    gps_lat: float
    gps_lon: float
