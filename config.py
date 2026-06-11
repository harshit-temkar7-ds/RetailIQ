"""
config.py — Application configuration management using pydantic-settings.
All settings can be overridden via environment variables or a .env file.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    # ── App ──────────────────────────────────────────────────────────────────
    APP_NAME: str = "Retail Sales Analytics Dashboard"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = (
        "A production-ready retail sales analytics API with KPIs, trends, "
        "customer segmentation, and regional analysis."
    )
    DEBUG: bool = Field(default=False, description="Enable debug mode")
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ── Database ─────────────────────────────────────────────────────────────
    DATABASE_URL: str = f"sqlite+aiosqlite:///{BASE_DIR}/data/retail_sales.db"
    DATABASE_ECHO: bool = False

    # ── Paths ─────────────────────────────────────────────────────────────────
    DATA_DIR: Path = BASE_DIR / "data"
    SQL_DIR: Path = BASE_DIR / "sql"
    LOGS_DIR: Path = BASE_DIR / "logs"
    ASSETS_DIR: Path = BASE_DIR / "assets"
    TEMPLATES_DIR: Path = BASE_DIR / "app" / "templates"

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    LOG_ROTATION: str = "10 MB"
    LOG_RETENTION: str = "30 days"

    # ── Data Generation ───────────────────────────────────────────────────────
    SAMPLE_ROWS: int = 50_000
    RANDOM_SEED: int = 42

    # ── CORS ─────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: list[str] = ["*"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()

# Ensure directories exist at import time
for _dir in [settings.DATA_DIR, settings.LOGS_DIR, settings.ASSETS_DIR]:
    _dir.mkdir(parents=True, exist_ok=True)
