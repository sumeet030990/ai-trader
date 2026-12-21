from functools import lru_cache

from pydantic import PositiveInt, SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings, read from environment variables and the .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "AI Trader API"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_PREFIX: str = "/api"

    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = "ai_trader"
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # Redis holds the queue of background jobs for Celery.
    REDIS_URL: str = "redis://localhost:6379/0"
    HEARTBEAT_INTERVAL_SECONDS: PositiveInt = 60

    # Binance real-account keys. The contract tests only read balance and positions with them.
    # Turn withdrawals off on this key; the adapter refuses to place orders in live mode.
    BINANCE_API_KEY: SecretStr = SecretStr("")
    BINANCE_API_SECRET: SecretStr = SecretStr("")
    # Binance demo trading keys (pretend money), used by the order contract tests.
    BINANCE_DEMO_API_KEY: SecretStr = SecretStr("")
    BINANCE_DEMO_API_SECRET: SecretStr = SecretStr("")

    # Signs login tokens. Use a long random value, e.g. `openssl rand -hex 32`.
    JWT_SECRET_KEY: SecretStr = SecretStr("")
    ACCESS_TOKEN_EXPIRE_MINUTES: PositiveInt = 15
    REFRESH_TOKEN_EXPIRE_DAYS: PositiveInt = 7
    # The app has one user. Turn this on to create the account, then turn it off again.
    ALLOW_REGISTRATION: bool = False

    CORS_ORIGINS: list[str] = ["http://localhost:3000"]
    LOG_LEVEL: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
