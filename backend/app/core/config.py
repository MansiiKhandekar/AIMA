"""
AMIA — Application Configuration
Reads all settings from environment variables / .env file.
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ───────────────────────────────────────────────────────────────────
    APP_ENV: str = "development"
    APP_DEBUG: bool = True

    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite+aiosqlite:///./amia.db"

    # ── CORS ──────────────────────────────────────────────────────────────────
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # ── API Keys ──────────────────────────────────────────────────────────────
    NEWS_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    # ── Reddit ────────────────────────────────────────────────────────────────
    REDDIT_CLIENT_ID: str = ""
    REDDIT_CLIENT_SECRET: str = ""
    REDDIT_USER_AGENT: str = "amia-sentiment-agent/1.0"

    # ── Pipeline ──────────────────────────────────────────────────────────────
    PIPELINE_INTERVAL_MINUTES: int = 15
    MIN_BREAKOUT_CONFIDENCE: float = 0.55
    MAX_FALSE_BREAKOUT_THRESHOLD: float = 0.65
    WATCHLIST_MAX_TICKERS: int = 50

    # ── LLM ───────────────────────────────────────────────────────────────────
    LLM_PROVIDER: str = "template"   # openai | anthropic | template
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_MAX_TOKENS: int = 1000


# Singleton — import this everywhere
settings = Settings()
