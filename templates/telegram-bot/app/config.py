"""The only module that reads environment variables (D-06)."""

from enum import StrEnum
from functools import lru_cache
from typing import Annotated, Any

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

from app.i18n import SUPPORTED


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TEST = "test"
    PRODUCTION = "production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: Environment = Environment.DEVELOPMENT
    log_level: str = "INFO"
    telegram_bot_token: SecretStr  # no default
    # Comma or space separated Telegram user ids. Empty means deny all (D-57).
    allowed_user_ids: Annotated[list[int], NoDecode] = []
    default_language: str = "en"
    telegram_health_file: str = "/tmp/bot-heartbeat"  # noqa: S108
    database_url: SecretStr | None = None  # [db]

    @field_validator("allowed_user_ids", mode="before")
    @classmethod
    def _parse_ids(cls, value: Any) -> Any:
        if isinstance(value, str):
            return [int(part) for part in value.replace(",", " ").split()]
        return value

    @field_validator("default_language")
    @classmethod
    def _known_language(cls, value: str) -> str:
        if value not in SUPPORTED:
            raise ValueError(f"DEFAULT_LANGUAGE must be one of {SUPPORTED}")
        return value

    @model_validator(mode="after")
    def _production_checks(self) -> "Settings":
        if self.environment is not Environment.PRODUCTION:
            return self
        if not self.telegram_bot_token.get_secret_value().strip():
            raise ValueError("TELEGRAM_BOT_TOKEN is empty")
        if self.database_url is None:  # [db]
            raise ValueError("DATABASE_URL is required in production")  # [db]
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
