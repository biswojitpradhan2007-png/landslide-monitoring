"""Database connection and utility functions."""
import logging
from motor.motor_asyncio import AsyncClient, AsyncDatabase
from pymongo import ASCENDING, DESCENDING
from datetime import datetime, timedelta
from typing import List, Optional

from config import settings
from schemas import NodeSchema, SensorReadingSchema, AlertSchema

logger = logging.getLogger(__name__)

class Database:
    client: Optional[AsyncClient] = None
    db: Optional[AsyncDatabase] = None

db = Database()

async def connect_to_mongo():
    """Connect to MongoDB."""
    db.client = AsyncClient(settings.mongodb_url)
    db.db = db.client[settings.database_name]
    logger.info("Connected to MongoDB")
    await create_indexes()

async def close_mongo_connection():
    """Close MongoDB connection."""
    if db.client:
        db.client.close()
        logger.info("Closed MongoDB connection")

async def create_indexes():
    """Create necessary database indexes."""
    if db.db:
        await db.db.sensor_readings.create_index([("node_id", ASCENDING), ("timestamp", DESCENDING)])
        await db.db.sensor_readings.create_index([("timestamp", DESCENDING)])
        await db.db.nodes.create_index([("node_id", ASCENDING)], unique=True)
        await db.db.alerts.create_index([("node_id", ASCENDING), ("timestamp", DESCENDING)])
        await db.db.alerts.create_index([("timestamp", DESCENDING)])
        logger.info("Indexes created")

async def get_node_by_id(node_id: str) -> Optional[NodeSchema]:
    """Get node by node_id."""
    if not db.db:
        return None
    doc = await db.db.nodes.find_one({"node_id": node_id})
    if doc:
        return NodeSchema(**doc)
    return None

async def get_all_nodes() -> List[NodeSchema]:
    """Get all nodes."""
    if not db.db:
        return []
    docs = await db.db.nodes.find().to_list(None)
    return [NodeSchema(**doc) for doc in docs]

async def create_or_update_node(node: NodeSchema) -> NodeSchema:
    """Create or update a node."""
    if not db.db:
        return node
    node_dict = node.dict(by_alias=True, exclude_none=True)
    node_dict["updated_at"] = datetime.utcnow()
    
    result = await db.db.nodes.update_one(
        {"node_id": node.node_id},
        {"$set": node_dict},
        upsert=True
    )
    return node

async def save_sensor_reading(reading: SensorReadingSchema) -> SensorReadingSchema:
    """Save a sensor reading."""
    if not db.db:
        return reading
    reading_dict = reading.dict(by_alias=True, exclude_none=True)
    result = await db.db.sensor_readings.insert_one(reading_dict)
    reading.id = result.inserted_id
    return reading

async def get_latest_reading(node_id: str) -> Optional[SensorReadingSchema]:
    """Get latest sensor reading for a node."""
    if not db.db:
        return None
    doc = await db.db.sensor_readings.find_one(
        {"node_id": node_id},
        sort=[("timestamp", DESCENDING)]
    )
    if doc:
        return SensorReadingSchema(**doc)
    return None

async def get_readings_for_node(node_id: str, hours: int = 24) -> List[SensorReadingSchema]:
    """Get sensor readings for a node in the last N hours."""
    if not db.db:
        return []
    since = datetime.utcnow() - timedelta(hours=hours)
    docs = await db.db.sensor_readings.find(
        {
            "node_id": node_id,
            "timestamp": {"$gte": since}
        },
        sort=[("timestamp", ASCENDING)]
    ).to_list(None)
    return [SensorReadingSchema(**doc) for doc in docs]

async def save_alert(alert: AlertSchema) -> AlertSchema:
    """Save an alert."""
    if not db.db:
        return alert
    alert_dict = alert.dict(by_alias=True, exclude_none=True)
    result = await db.db.alerts.insert_one(alert_dict)
    alert.id = result.inserted_id
    return alert

async def get_recent_alerts(limit: int = 50, hours: int = 24) -> List[AlertSchema]:
    """Get recent alerts."""
    if not db.db:
        return []
    since = datetime.utcnow() - timedelta(hours=hours)
    docs = await db.db.alerts.find(
        {"timestamp": {"$gte": since}},
        sort=[("timestamp", DESCENDING)]
    ).to_list(limit)
    return [AlertSchema(**doc) for doc in docs]

async def get_last_alert_for_node(node_id: str) -> Optional[AlertSchema]:
    """Get the last alert for a node."""
    if not db.db:
        return None
    doc = await db.db.alerts.find_one(
        {"node_id": node_id},
        sort=[("timestamp", DESCENDING)]
    )
    if doc:
        return AlertSchema(**doc)
    return None
