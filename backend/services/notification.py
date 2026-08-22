"""Email and SMS notification service."""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
from config import settings

logger = logging.getLogger(__name__)

class NotificationService:
    @staticmethod
    async def send_email(
        subject: str,
        body: str,
        to_emails: Optional[List[str]] = None
    ) -> bool:
        """Send email alert."""
        if not to_emails:
            to_emails = [settings.alert_email_to]
        
        try:
            if not settings.smtp_username or not settings.smtp_password:
                logger.warning("Email credentials not configured. Skipping email send.")
                return False
            
            msg = MIMEMultipart()
            msg["From"] = settings.alert_email_from
            msg["To"] = ", ".join(to_emails)
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))
            
            server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
            server.starttls()
            server.login(settings.smtp_username, settings.smtp_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email sent to {to_emails}")
            return True
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False

    @staticmethod
    async def send_sms(phone_number: str, message: str) -> bool:
        """Send SMS alert via Twilio (or mock)."""
        if not settings.enable_sms_alerts:
            logger.info(f"SMS alerts disabled. Would send to {phone_number}: {message}")
            return False
        
        try:
            logger.info(f"SMS would be sent to {phone_number}: {message}")
            return False
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            return False

    @staticmethod
    def format_alert_email(node_id: str, risk_score: float, risk_level: str, sensor_data: dict) -> tuple:
        """Format alert email subject and body."""
        subject = f"🚨 HIGH LANDSLIDE RISK ALERT - {node_id}"
        
        body = f"""
LANDSLIDE RISK MONITORING SYSTEM - ALERT

Node ID: {node_id}
Risk Level: {risk_level.upper()}
Risk Score: {risk_score:.2%}

Current Sensor Readings:
- Soil Moisture: {sensor_data.get('soil_moisture', 'N/A')}%
- Rainfall: {sensor_data.get('rainfall', 'N/A')} mm
- Tilt X: {sensor_data.get('tilt_x', 'N/A')}°
- Tilt Y: {sensor_data.get('tilt_y', 'N/A')}°
- Vibration: {sensor_data.get('vibration', 'N/A')} Hz
- Temperature: {sensor_data.get('temperature', 'N/A')}°C
- Humidity: {sensor_data.get('humidity', 'N/A')}%

ACTION REQUIRED:
Please review the monitoring dashboard and take necessary precautions.

Dashboard: http://localhost:5173
        """
        
        return subject, body
