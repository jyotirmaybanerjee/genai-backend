from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    """Application configuration settings."""
    
    # API Configuration
    api_title: str = "AutoAI Backend API"
    api_version: str = "1.0.0"
    api_description: str = "A backend service for AI-powered content generation"
    
    # CORS Configuration
    cors_origins: List[str] = ["http://localhost:3000"]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]
    
    # AI Model API Keys
    openai_api_key: str = ""
    gemini_api_key: str = ""
    mistral_api_key: str = ""
    
    # External API Keys
    unsplash_api_key: str = ""
    
    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Request Configuration
    max_prompt_length: int = 1000
    max_image_size_mb: int = 10
    request_timeout: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "allow"  # Allow extra fields from environment

# Global settings instance
settings = Settings()

# Load environment variables
if os.path.exists(".env"):
    from dotenv import load_dotenv
    load_dotenv()
    
    # Override settings with environment variables
    settings.unsplash_api_key = os.getenv("UNSPLASH_API_KEY", "")
    settings.cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
