"""GigShield Backend Configuration."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    
    DATABASE_URL: str = "postgresql://gigshield:gigshield123@localhost:5432/gigshield"

    
    REDIS_URL: str = "redis://localhost:6379/0"

    
    OPENWEATHERMAP_API_KEY: str = ""

    
    IQAIR_API_KEY: str = ""

    
    FIREBASE_PROJECT_ID: str = ""
    FIREBASE_CREDENTIALS_PATH: str = "firebase-credentials.json"

    
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""

    
    ML_SERVICE_URL: str = "http://localhost:8001"

    
    APP_ENV: str = "development"
    APP_SECRET_KEY: str = "dev-secret-key-change-in-production"

    class Config:
        env_file = ".env"
        extra = "allow"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
