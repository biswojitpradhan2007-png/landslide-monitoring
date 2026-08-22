"""Alert logic and management."""
import logging
from datetime import datetime, timedelta
from typing import Optional
from db import save_alert, get_last_alert_for_node, get_readings_for_node
from schemas import AlertSchema
from services.notification import NotificationService
from config import settings

logger = logging.getLogger(__name__)

class AlertService:
    @staticmethod
    async def process_risk_and_alert(
        node_id: str,
        risk_score: float,
        risk_level: str,
        sensor_data: dict
    ) -> Optional[AlertSchema]:
        """Check if alert should be triggered and send notifications."""
        
        if risk_score < settings.risk_threshold:
            return None
        
        last_alert = await get_last_alert_for_node(node_id)
        if last_alert:
            time_since_last = datetime.utcnow() - last_alert.timestamp
            if time_since_last < timedelta(minutes=settings.alert_cooldown_minutes):
                logger.info(f"Alert cooldown active for {node_id}. Skipping.")
                return None
        
        alert = AlertSchema(
            node_id=node_id,
            timestamp=datetime.utcnow(),
            risk_score=risk_score,
            risk_level=risk_level,
            message=f"High landslide risk detected at {node_id} (score: {risk_score:.2f})",
            sent_channels=[]
        )
        
        subject, body = NotificationService.format_alert_email(
            node_id, risk_score, risk_level, sensor_data
        )
        
        email_sent = await NotificationService.send_email(subject, body)
        if email_sent:
            alert.sent_channels.append("email")
        
        sms_sent = await NotificationService.send_sms(
            settings.twilio_phone_to,
            f"ALERT: High landslide risk at {node_id}. Risk: {risk_score:.0%}"
        )
        if sms_sent:
            alert.sent_channels.append("sms")
        
        saved_alert = await save_alert(alert)
        logger.info(f"Alert created for {node_id}: {alert.message}")
        
        return saved_alert
