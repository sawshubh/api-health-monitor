from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    concurrent_request_limit: int = 10
    request_timeout_total: float = 15.0
    request_timeout_connect: float = 5.0
    request_timeout_sock_read: float = 10.0
    max_retries: int = 1
    retry_delay_seconds: float = 2.0
    user_agent: str = "APIHealthMonitor/1.0"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()