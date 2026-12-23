from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=REPO_ROOT / ".env", extra="ignore")

    anthropic_api_key: str = ""
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "medint"
    trials_url: str = "http://localhost:8090"

    # Small steps (understand, pick papers, rank trials) and the answer itself
    helper_model: str = "claude-haiku-5-5"
    answer_model: str = "claude-opus-5-6"

    # A good reply from the trials service takes up to 15 s, so a shorter timeout would discard good data
    trials_timeout_seconds: float = 20
    trials_max_attempts: int = 4
    trials_backoff_seconds: float = 0.5
    trials_cache_hours: float = 24
    trials_prewarm: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
