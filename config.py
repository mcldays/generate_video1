"""Configuration settings for the application."""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    kling_access_key: str = Field(..., env="KLING_ACCESS_KEY")
    kling_secret_key: str = Field(..., env="KLING_SECRET_KEY")
    kling_api_base_url: str = Field(
        default="https://api.klingai.com",
        env="KLING_API_BASE_URL"
    )
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
