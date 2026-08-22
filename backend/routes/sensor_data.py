"""POST /sensor-data endpoint for receiving sensor readings."""
import logging
from fastapi import APIRouter, HTTPException, Header, status
from datetime import datetime
from typing import Optional

from models import SensorReadingRequest, SensorReadingResponse
from schemas import SensorReadingSchema, NodeSchema
from db import save_sensor_reading, get_readings_for_node, get_node_by_id, create_or_update_node
from ml_service import get_ml_service
from alert_service import AlertService
from config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/sensor-data", response_model=SensorReadingResponse)
async def receive_sensor_data(
    data: SensorReadingRequest,
    x_api_key: Optional[str] = Header(None)
):
    """Receive sensor data from ESP32 nodes."""
    
    if x_api_key != settings.api_key:
        logger.warning(f"Invalid API key attempt: {x_api_key}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    node = await get_node_by_id(data.node_id)
    if not node:
        node = NodeSchema(
            node_id=data.node_id,
            location_name=f"Node {data.node_id}",
            gps_lat=data.gps_lat if data.gps_lat else 0.0,
            gps_lon=data.gps_lon if data.gps_lon else 0.0,
            status="active",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        await create_or_update_node(node)
    
    ml_service = get_ml_service()
    historical_readings = await get_readings_for_node(data.node_id, hours=24)
    historical_list = [r.dict() for r in historical_readings]
    
    sensor_dict = data.dict()
    risk_score, risk_level = ml_service.compute_risk(sensor_dict, historical_list)
    
    reading = SensorReadingSchema(
        node_id=data.node_id,
        timestamp=data.timestamp,
        soil_moisture=data.soil_moisture,
        rainfall=data.rainfall,
        tilt_x=data.tilt_x,
        tilt_y=data.tilt_y,
        vibration=data.vibration,
        temperature=data.temperature,
        humidity=data.humidity,
        gps_lat=data.gps_lat,
        gps_lon=data.gps_lon,
        risk_score=risk_score,
        risk_level=risk_level
    )
    saved_reading = await save_sensor_reading(reading)
    logger.info(f"Sensor reading saved for {data.node_id}: risk={risk_score:.2f}")
    
    await AlertService.process_risk_and_alert(
        data.node_id, risk_score, risk_level, sensor_dict
    )
    
    return SensorReadingResponse(
        node_id=data.node_id,
        timestamp=data.timestamp,
        risk_score=risk_score,
        risk_level=risk_level,
        message=f"Reading processed. Risk level: {risk_level}"
    )
