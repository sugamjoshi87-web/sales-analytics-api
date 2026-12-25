
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Database configuration
    DB_HOST: str
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

    # Load environment variables from .env
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# Create settings object
settings = Settings()
