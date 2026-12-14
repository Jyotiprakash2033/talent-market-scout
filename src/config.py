
from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Central configuration for the Talent Market Scout agent."""

    # Language model
    llm_provider: str = "google"
    llm_model: str = "gemini-3.5-flash-lite"
    google_api_key: SecretStr | None = None

    # Jobs data provider
    jobs_provider: str = "jsearch"

    # Adzuna
    adzuna_app_id: str | None = None
    adzuna_app_key: SecretStr | None = None

    # JSearch
    jsearch_api_key: SecretStr | None = None
    jsearch_base_url: str = (
        "https://api.openwebninja.com/jsearch"
    )

    # Jobs API budget
    max_jobs_api_calls_per_run: int = Field(
        default=10, ge=1
    )
    jsearch_monthly_quota: int = Field(
        default=200, ge=1
    )

    # Search configuration
    target_postings: int = Field(default=100, ge=1)
    min_postings: int = Field(default=30, ge=1)
    max_search_retries: int = Field(default=2, ge=0, le=2)
    search_days: int = Field(default=30, ge=1)

    # Analysis configuration
    batch_size: int = Field(default=20, ge=1, le=200)
    max_clarification_rounds: int = Field(default=3, ge=1)

    # API configuration
    request_timeout: float = Field(default=30.0, gt=0)
    api_max_retries: int = Field(default=2, ge=0)
    llm_max_retries: int = Field(default=2, ge=0)

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache application settings."""
    return Settings()
