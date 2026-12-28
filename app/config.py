
from typing import Literal
from pydantic import model_validator, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Application configuration
    APP_ENV: Literal["development", "testing", "production"] = "development"
    DEBUG: bool = False

    # Authentication configuration
    API_KEY: str = Field(min_length=32)

    # CORS configuration
    ALLOWED_ORIGINS: str = "http://localhost:3000"

    # Database configuration
    DB_HOST: str
    DB_PORT: int = 4000
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DB_SSL_VERIFY: bool = True
    DB_SSL_CA: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.APP_ENV == "production" and self.DEBUG:
            raise ValueError("DEBUG must be False in production")
        return self


settings = Settings()
