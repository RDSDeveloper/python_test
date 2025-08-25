"""
Configuration settings for Amazon SP-API ETL.
"""
import os
from typing import Optional
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Amazon SP-API Configuration
    lwa_client_id: str = Field(..., env="LWA_CLIENT_ID")
    lwa_client_secret: str = Field(..., env="LWA_CLIENT_SECRET")
    lwa_refresh_token: str = Field(..., env="LWA_REFRESH_TOKEN")
    aws_access_key_id: str = Field(..., env="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: str = Field(..., env="AWS_SECRET_ACCESS_KEY")
    role_arn: Optional[str] = Field(None, env="ROLE_ARN")
    sp_api_region: str = Field("us-east-1", env="SP_API_REGION")
    marketplace_id: str = Field(..., env="MARKETPLACE_ID")
    
    # Database Configuration
    postgres_db: str = Field("sp_api_etl", env="POSTGRES_DB")
    postgres_user: str = Field("etl_user", env="POSTGRES_USER")
    postgres_password: str = Field("etl_password", env="POSTGRES_PASSWORD")
    postgres_host: str = Field("postgres", env="POSTGRES_HOST")
    postgres_port: int = Field(5432, env="POSTGRES_PORT")
    
    # Application Configuration
    log_level: str = Field("INFO", env="LOG_LEVEL")
    batch_size: int = Field(1000, env="BATCH_SIZE")
    max_retries: int = Field(3, env="MAX_RETRIES")
    rate_limit_per_second: float = Field(0.5, env="RATE_LIMIT_PER_SECOND")
    burst_limit: int = Field(10, env="BURST_LIMIT")
    
    # Default Date Range
    default_posted_after: str = Field("2024-01-01T00:00:00Z", env="DEFAULT_POSTED_AFTER")
    default_posted_before: str = Field("2024-12-31T23:59:59Z", env="DEFAULT_POSTED_BEFORE")
    
    # SP-API Endpoints
    @property
    def sp_api_base_url(self) -> str:
        """Get the base URL for SP-API based on region."""
        region_map = {
            "us-east-1": "https://sellingpartnerapi-na.amazon.com",
            "eu-west-1": "https://sellingpartnerapi-eu.amazon.com",
            "us-west-2": "https://sellingpartnerapi-fe.amazon.com"
        }
        return region_map.get(self.sp_api_region, region_map["us-east-1"])
    
    @property
    def database_url(self) -> str:
        """Get the database connection URL."""
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
