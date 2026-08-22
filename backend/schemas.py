"""MongoDB document schemas using Pydantic for validation."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

class NodeSchema(BaseModel):
    """MongoDB 'nodes' collection document."""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    node_id: str
    location_name: str
    gps_lat: float
    gps_lon: float
    status: str
    created_at: datetime
    updated_at: datetime
    metadata: Optional[dict] = {}

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True

class SensorReadingSchema(BaseModel):
    """MongoDB 'sensor_readings' collection document."""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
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
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    features_used: Optional[dict] = {}

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True

class AlertSchema(BaseModel):
    """MongoDB 'alerts' collection document."""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    node_id: str
    timestamp: datetime
    risk_score: float
    risk_level: str
    message: str
    sent_channels: List[str]
    acknowledged: bool = False
    acknowledged_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
