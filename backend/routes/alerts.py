"""GET /alerts endpoint."""
import logging
from fastapi import APIRouter, Query
from typing import List

from models import AlertRecord
from db import get_recent_alerts

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/alerts", response_model=List[AlertRecord])
async def get_alerts(
    limit: int = Query(50, ge=1, le=100),
    hours: int = Query(24, ge=1, le=720)
):
    """Get recent alerts, paginated."""
    alerts = await get_recent_alerts(limit=limit, hours=hours)
    
    return [
        AlertRecord(
            alert_id=str(a.id),
            node_id=a.node_id,
            timestamp=a.timestamp,
            risk_score=a.risk_score,
            risk_level=a.risk_level,
            message=a.message,
            sent_channels=a.sent_channels
        )
        for a in alerts
    ]
