"""
app/api/kpi.py — KPI endpoints.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.services.kpi_service import get_overall_kpis, get_yearly_kpis, get_quarterly_kpis
from app.utils.logger import logger

router = APIRouter(prefix="/kpi", tags=["KPIs"])


@router.get("/overview", summary="Overall KPIs across all years")
async def overview_kpis():
    logger.info("GET /kpi/overview")
    data = get_overall_kpis()
    return {"success": True, "data": data}


@router.get("/yearly", summary="KPIs broken down by year")
async def yearly_kpis():
    logger.info("GET /kpi/yearly")
    data = get_yearly_kpis()
    return {"success": True, "data": data}


@router.get("/quarterly", summary="KPIs broken down by quarter")
async def quarterly_kpis():
    logger.info("GET /kpi/quarterly")
    data = get_quarterly_kpis()
    return {"success": True, "data": data}
