"""
app/services/data_loader.py — Loads sales & customer DataFrames from SQLite once,
then caches them in memory for fast repeated queries.
"""

from __future__ import annotations

import sqlite3
from functools import lru_cache
from pathlib import Path

import pandas as pd

from config import settings
from app.utils.logger import logger
from app.utils.exceptions import DataNotReadyError


def _db_path() -> Path:
    return settings.DATA_DIR / "retail_sales.db"


def _require_db() -> None:
    path = _db_path()
    if not path.exists():
        raise DataNotReadyError(
            "Database not found. Run: python sample_data_generator.py"
        )


@lru_cache(maxsize=1)
def load_sales() -> pd.DataFrame:
    _require_db()
    logger.info("Loading sales DataFrame from SQLite…")
    conn = sqlite3.connect(_db_path())
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    logger.info(f"Sales loaded: {len(df):,} rows")
    return df


@lru_cache(maxsize=1)
def load_customers() -> pd.DataFrame:
    _require_db()
    logger.info("Loading customers DataFrame from SQLite…")
    conn = sqlite3.connect(_db_path())
    df = pd.read_sql_query("SELECT * FROM customers", conn)
    conn.close()
    df["join_date"] = pd.to_datetime(df["join_date"])
    logger.info(f"Customers loaded: {len(df):,} rows")
    return df


def reload_data() -> None:
    """Invalidate caches so fresh data is loaded on next access."""
    load_sales.cache_clear()
    load_customers.cache_clear()
    logger.info("Data cache cleared.")
