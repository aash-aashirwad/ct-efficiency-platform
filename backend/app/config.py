from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""

    # API
    api_title: str = "CT Efficiency Platform"
    api_version: str = "0.1.0"
    debug: bool = False

    # Claude API
    anthropic_api_key: str
    claude_model: str = "claude-3-5-sonnet-20241022"
    claude_max_tokens: int = 1024

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Database
    database_url: str = "postgresql://postgres:password@localhost:5432/ct_efficiency"

    # Monitoring
    enable_monitoring: bool = True
    prometheus_port: int = 9090

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()