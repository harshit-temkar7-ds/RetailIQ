"""
app/utils/logger.py — Centralised Loguru logger with file rotation.
"""

import sys
from pathlib import Path

from loguru import logger

from config import settings

# Remove default handler
logger.remove()

# Console handler — coloured, human-readable
logger.add(
    sys.stdout,
    level=settings.LOG_LEVEL,
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> — "
        "<level>{message}</level>"
    ),
    colorize=True,
)

# File handler — JSON-friendly, rotated
_log_file = Path(settings.LOG_FILE)
_log_file.parent.mkdir(parents=True, exist_ok=True)

logger.add(
    str(_log_file),
    level=settings.LOG_LEVEL,
    rotation=settings.LOG_ROTATION,
    retention=settings.LOG_RETENTION,
    encoding="utf-8",
    format=(
        "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
        "{name}:{function}:{line} — {message}"
    ),
    enqueue=True,
)

__all__ = ["logger"]
