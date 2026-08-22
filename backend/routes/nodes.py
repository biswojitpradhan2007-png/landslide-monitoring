"""GET /nodes endpoints."""
import logging
from fastapi import APIRouter, HTTPException
from typing import List

from models import NodeInfo
from db import get_all_nodes, get_node_by_id, get_latest_reading

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/nodes", response_model=List[NodeInfo])
async def get_nodes():
    """Get all nodes with their latest readings and risk levels."""
    nodes = await get_all_nodes()
    
    result = []
    for node in nodes:
        latest_reading = await get_latest_reading(node.node_id)
        
        node_info = NodeInfo(
            node_id=node.node_id,
            location_name=node.location_name,
            gps_lat=node.gps_lat,
            gps_lon=node.gps_lon,
            status=node.status,
            latest_reading=latest_reading,
            latest_risk_level=latest_reading.risk_level if latest_reading else "unknown",
            latest_risk_score=latest_reading.risk_score if latest_reading else 0.0,
            last_update=latest_reading.timestamp if latest_reading else node.updated_at
        )
        result.append(node_info)
    
    return result

@router.get("/nodes/{node_id}", response_model=NodeInfo)
async def get_node(node_id: str):
    """Get a specific node with latest reading."""
    node = await get_node_by_id(node_id)
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    
    latest_reading = await get_latest_reading(node_id)
    
    return NodeInfo(
        node_id=node.node_id,
        location_name=node.location_name,
        gps_lat=node.gps_lat,
        gps_lon=node.gps_lon,
        status=node.status,
        latest_reading=latest_reading,
        latest_risk_level=latest_reading.risk_level if latest_reading else "unknown",
        latest_risk_score=latest_reading.risk_score if latest_reading else 0.0,
        last_update=latest_reading.timestamp if latest_reading else node.updated_at
    )
