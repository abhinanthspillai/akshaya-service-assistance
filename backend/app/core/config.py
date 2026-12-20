from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    database_url: str = "postgresql+psycopg://akshaya_app:change_me@localhost:5432/akshaya"
    jwt_secret_key: str = Field(default="replace_with_secure_secret_at_least_32_chars_long")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: str = "http://localhost:5173,https://sahaya2.netlify.app"
    file_storage_path: str = "./storage"
    max_upload_size_bytes: int = 10 * 1024 * 1024
    vault_quota_bytes: int = 50 * 1024 * 1024
    razorpay_key_id: str = "rzp_test_placeholder"
    razorpay_key_secret: str = "placeholder_secret"


@lru_cache
def get_settings() -> Settings:
    return Settings()
