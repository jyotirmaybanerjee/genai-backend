from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    """Application configuration settings."""
    
    # API Configuration
    api_title: str = "AutoAI Backend API"
    api_version: str = "1.0.0"
    api_description: str = "A backend service for AI-powered content generation"
    environment: str = "development"  # development|staging|production
    
    # CORS Configuration
    cors_origins: List[str] = ["http://localhost:3000"]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]
    
    # API Auth
    api_key_header_name: str = "x-api-key"
    api_keys: List[str] = []  # comma-separated in env API_KEYS
    
    # Metrics protection
    protect_metrics: bool = True
    metrics_api_keys: List[str] = []  # comma-separated in env METRICS_API_KEYS (falls back to API_KEYS)
    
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

    # Rate limiting
    rate_limit_default: str = "20/minute"  # e.g., "100/minute"
    rate_limit_burst: int = 20

    # Metrics
    enable_metrics: bool = True

    # Sentry
    sentry_dsn: str = ""
    sentry_traces_sample_rate: float = 0.0
    sentry_profiles_sample_rate: float = 0.0
    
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
    api_keys_env = os.getenv("API_KEYS", "").strip()
    if api_keys_env:
        settings.api_keys = [k.strip() for k in api_keys_env.split(",") if k.strip()]
    metrics_keys_env = os.getenv("METRICS_API_KEYS", "").strip()
    if metrics_keys_env:
        settings.metrics_api_keys = [k.strip() for k in metrics_keys_env.split(",") if k.strip()]
