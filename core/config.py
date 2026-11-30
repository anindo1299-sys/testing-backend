from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Setting(BaseSettings):
    DATABASE_URL: str
    DATABASE_SYNC_URL: str
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    API_AUTH_KEY: str
    TIDB_SSL_CA: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

@lru_cache
def get_settings():
    return Setting()