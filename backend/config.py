"""
Configuración centralizada de la aplicación
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Configuración de la aplicación"""
    
    # ===================================
    # API KEYS
    # ===================================
    GEMINI_API_KEY: str
    WHAPI_TOKEN: Optional[str] = None
    WHAPI_API_URL: str = "https://gate.whapi.cloud"
    
    # ===================================
    # DATABASE
    # ===================================
    DATABASE_URL: str
    MONGODB_URL: str
    MONGODB_DB: str = "bolivia_entrepreneurs_docs"
    REDIS_URL: Optional[str] = None  # Opcional - solo para caché
    
    # ===================================
    # FASTAPI
    # ===================================
    FASTAPI_HOST: str = "0.0.0.0"
    FASTAPI_PORT: int = 8000
    FASTAPI_RELOAD: bool = True
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # ===================================
    # SECURITY
    # ===================================
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 30
    
    # ===================================
    # CREWAI
    # ===================================
    CREWAI_TELEMETRY: bool = False
    MAX_ITERATIONS: int = 10
    TIMEOUT_SECONDS: int = 120
    
    # ===================================
    # FILE STORAGE
    # ===================================
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 25
    ALLOWED_FILE_TYPES: str = "pdf,xlsx,csv,jpg,png"
    
    # ===================================
    # ENVIRONMENT
    # ===================================
    ENVIRONMENT: str = "development"
    
    # ===================================
    # EXTERNAL APIS
    # ===================================
    INE_API_URL: Optional[str] = None
    INE_API_KEY: Optional[str] = None
    SIN_API_URL: Optional[str] = None
    SIN_API_KEY: Optional[str] = None
    
    # ElevenLabs Audio API
    ELEVENLABS_API_KEY: Optional[str] = None
    ELEVENLABS_VOICE_ID: Optional[str] = "21m00Tcm4TlvDq8ikWAM"  # Rachel (default)
    ELEVENLABS_MODEL_ID: str = "eleven_multilingual_v2"  # Soporta español
    
    # OpenAI API (para Whisper STT)
    OPENAI_API_KEY: Optional[str] = None
    
    # Campos opcionales de Postgres (no usados directamente)
    POSTGRES_USER: Optional[str] = None
    POSTGRES_PASSWORD: Optional[str] = None
    POSTGRES_DB: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"  # Permitir campos extra


# Instancia global de configuración
settings = Settings()

# Crear directorios necesarios
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
Path("logs").mkdir(exist_ok=True)

# Configurar logging
import logging
from loguru import logger
import sys

# Configurar loguru con encoding UTF-8
logger.remove()
logger.add(
    sys.stdout,
    level=settings.LOG_LEVEL,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    enqueue=True
)
logger.add(
    "logs/app_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="30 days",
    level="INFO",
    encoding="utf-8"
)

