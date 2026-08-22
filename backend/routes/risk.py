"""GET /risk endpoint for current risk summary."""
import logging
from fastapi import APIRouter
from typing import List

from models import RiskSummary
from db import get_all_nodes, get_latest_reading

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/risk", response_model=List[RiskSummary])
async def get_risk_summary():
    """Get current risk summary for all nodes."""
    nodes = await get_all_nodes()
    
    result = []
    for node in nodes:
        latest = await get_latest_reading(node.node_id)
        
        if latest:
            summary = RiskSummary(
                node_id=node.node_id,
                risk_level=latest.risk_level or "unknown",
                risk_score=latest.risk_score or 0.0,
                latest_reading_time=latest.timestamp,
                latest_soil_moisture=latest.soil_moisture,
                latest_rainfall=latest.rainfall,
                latest_tilt_x=latest.tilt_x,
                latest_tilt_y=latest.tilt_y
            )
            result.append(summary)
    
    return result
