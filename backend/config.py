from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "landslide_monitoring"
    api_key: str = "your-secret-api-key-here"
    
    risk_threshold: float = 0.7
    risk_threshold_medium: float = 0.4
    alert_cooldown_minutes: int = 30
    
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    alert_email_from: str = "alerts@landslide-monitoring.com"
    alert_email_to: str = "admin@landslide-monitoring.com"
    
    enable_sms_alerts: bool = False
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_from: str = ""
    twilio_phone_to: str = ""
    
    ml_model_path: str = "../ml/models/baseline_model.pkl"
    ml_scaler_path: str = "../ml/models/scaler.pkl"
    
    frontend_url: str = "http://localhost:5173"
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
