"""Application configuration module."""

from pydantic import EmailStr, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    app_title: str = 'Благотворительный фонд'
    app_description: str = 'Сервис для поддержки'
    database_url: str = 'sqlite+aiosqlite:///./fastapi.db'
    secret: str = Field(..., min_length=1)
    first_superuser_email: EmailStr | None = None
    first_superuser_password: str | None = None

    jwt_lifetime_seconds: int = Field(3600, gt=0)

    yandex_disk_token: str | None = None
    report_format: str = '%Y/%m/%d %H:%M:%S'

    model_config = SettingsConfigDict(
        env_file='.env',
        extra='ignore',
    )

    @field_validator('yandex_disk_token')
    @classmethod
    def strip_token(cls, value: str | None) -> str | None:
        """Strip whitespace and convert blank token to None."""
        if value is None:
            return None
        return value.strip() or None


# Global settings instance used across the application
settings = Settings()  # type: ignore[call-arg]
