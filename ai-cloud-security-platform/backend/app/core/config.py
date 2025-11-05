"""
Configuration settings for AI Cloud Security Platform
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # API Settings
    PROJECT_NAME: str = "AI Cloud Threat & Drift Monitor"
    VERSION: str = "1.0.0"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173", "*"]
    
    # Supabase
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    SUPABASE_SERVICE_KEY: str = os.getenv("SUPABASE_SERVICE_KEY", "")
    
    # Feature Flags
    ENABLE_DRIFT_DETECTION: bool = True
    ENABLE_THREAT_PREVENTION: bool = True
    ENABLE_CTIRA_INTEGRATION: bool = True
    ENABLE_AUTO_RETRAINING: bool = True
    ENABLE_XAI: bool = True
    
    # CTIRA Integration
    CTIRA_API_URL: str = os.getenv("CTIRA_API_URL", "http://localhost:8001")
    CTIRA_API_KEY: str = os.getenv("CTIRA_API_KEY", "ctira-dev-key-12345")
    
    # Drift Detection
    DRIFT_THRESHOLD: float = 0.3
    DRIFT_CHECK_INTERVAL: int = 300  # seconds
    
    # Threat Detection
    ANOMALY_THRESHOLD: float = 0.7
    THREAT_SEVERITY_THRESHOLD: str = "MEDIUM"
    
    # Model Training
    MODEL_UPLOAD_DIR: str = "./data/user_models"
    MODEL_REGISTRY_DIR: str = "./data/model_registry"
    TRAINING_DATA_DIR: str = "./data/training_data"
    
    # Cloud Connectors
    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")
    
    AZURE_SUBSCRIPTION_ID: str = os.getenv("AZURE_SUBSCRIPTION_ID", "")
    AZURE_TENANT_ID: str = os.getenv("AZURE_TENANT_ID", "")
    
    GCP_PROJECT_ID: str = os.getenv("GCP_PROJECT_ID", "")
    GCP_CREDENTIALS_PATH: str = os.getenv("GCP_CREDENTIALS_PATH", "")
    
    # Redis & Celery
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
    
    # AI Assistant (LLM)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = "gpt-3.5-turbo"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Allow extra fields in .env file


settings = Settings()
