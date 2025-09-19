"""
Configuration settings for the NFL Data Scraping API
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    API_HOST: str = "localhost"
    API_PORT: int = 8000
    API_DEBUG: bool = True
    
    # Scraping Configuration
    REQUEST_DELAY: float = 1.0  # Delay between requests in seconds
    MAX_RETRIES: int = 3
    TIMEOUT: int = 30
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create global settings instance
settings = Settings()

# Validate configuration
def validate_config():
    """Validate configuration settings"""
    if settings.API_PORT < 1 or settings.API_PORT > 65535:
        raise ValueError(f"Invalid API_PORT: {settings.API_PORT}")
    
    if settings.REQUEST_DELAY < 0:
        raise ValueError(f"REQUEST_DELAY must be positive: {settings.REQUEST_DELAY}")
    
    if settings.MAX_RETRIES < 1:
        raise ValueError(f"MAX_RETRIES must be at least 1: {settings.MAX_RETRIES}")
    
    if settings.TIMEOUT < 1:
        raise ValueError(f"TIMEOUT must be at least 1: {settings.TIMEOUT}")

# Validate on import
validate_config()