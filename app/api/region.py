"""
app/api/region.py — Regional analytics endpoints.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Path, Query

from app.services.region_service import (
    get_region_summary,
    get_city_summary,
    get_region_category_breakdown,
    get_region_monthly_trend,
)
from app.utils.logger import logger

router = APIRouter(prefix="/regions", tags=["Regions"])


@router.get("", summary="Revenue summary for all regions")
async def region_summary():
    logger.info("GET /regions")
    data = get_region_summary()
    return {"success": True, "data": data}


@router.get("/cities", summary="Top cities by revenue (optional region filter)")
async def city_summary(
    region: Optional[str] = Query(None, description="Filter to a single region"),
    top_n: int = Query(20, ge=1, le=100),
):
    logger.info(f"GET /regions/cities region={region}")
    data = get_city_summary(region=region, top_n=top_n)
    return {"success": True, "data": data}


@router.get("/category-breakdown", summary="Revenue by region × category")
async def region_category_breakdown():
    logger.info("GET /regions/category-breakdown")
    data = get_region_category_breakdown()
    return {"success": True, "data": data}


@router.get("/{region}/trend", summary="Monthly revenue trend for one region")
async def region_trend(
    region: str = Path(..., description="Region name e.g. South"),
):
    logger.info(f"GET /regions/{region}/trend")
    data = get_region_monthly_trend(region=region)
    return {"success": True, "data": data}
