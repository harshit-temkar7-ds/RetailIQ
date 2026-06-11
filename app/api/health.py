"""
app/api/health.py — Health & readiness endpoints.
"""

from __future__ import annotations

import time
from pathlib import Path

from fastapi import APIRouter

from config import settings

router = APIRouter(prefix="/health", tags=["Health"])

_START_TIME = time.time()


@router.get("", summary="Liveness probe")
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "uptime_seconds": round(time.time() - _START_TIME, 1),
    }


@router.get("/ready", summary="Readiness probe — checks DB file exists")
async def readiness_check():
    db = settings.DATA_DIR / "retail_sales.db"
    ready = db.exists()
    return {
        "status": "ready" if ready else "not_ready",
        "database": str(db),
        "database_exists": ready,
        "message": "OK" if ready else "Run: python sample_data_generator.py",
    }
