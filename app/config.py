from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    database_url: str = "mysql+aiomysql://user:password@localhost:3306/screening"

    s3_bucket: str = ""
    s3_region: str = "us-east-1"

    prefect_api_url: str = "http://localhost:4200/api"

    auth_secret: str = "change-me-in-production"

    cors_allowed_origins: list[str] = ["*"]

    log_level: str = "INFO"


settings = Settings()
