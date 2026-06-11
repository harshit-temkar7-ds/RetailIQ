"""
app/api/sales.py — Sales endpoints.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Query

from app.services.sales_service import (
    get_sales_paginated,
    get_monthly_trends,
    get_category_performance,
    get_top_products,
    get_payment_method_breakdown,
    get_weekday_analysis,
)
from app.utils.logger import logger

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.get("", summary="Paginated sales transactions with optional filters")
async def list_sales(
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Filter by year"),
    category: Optional[str] = Query(None, description="Filter by product category"),
    region: Optional[str] = Query(None, description="Filter by region"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=500, description="Records per page"),
):
    logger.info(f"GET /sales year={year} cat={category} region={region} page={page}")
    return get_sales_paginated(year=year, category=category, region=region,
                               page=page, page_size=page_size)


@router.get("/trends/monthly", summary="Monthly revenue & profit trends")
async def monthly_trends(
    year: Optional[int] = Query(None, ge=2000, le=2100),
    category: Optional[str] = Query(None),
):
    logger.info(f"GET /sales/trends/monthly year={year}")
    data = get_monthly_trends(year=year, category=category)
    return {"success": True, "data": data}


@router.get("/categories", summary="Revenue & profitability by product category")
async def category_performance(
    year: Optional[int] = Query(None, ge=2000, le=2100),
):
    logger.info(f"GET /sales/categories year={year}")
    data = get_category_performance(year=year)
    return {"success": True, "data": data}


@router.get("/products/top", summary="Top-N products by revenue")
async def top_products(
    n: int = Query(10, ge=1, le=100, description="Number of products to return"),
    year: Optional[int] = Query(None, ge=2000, le=2100),
    category: Optional[str] = Query(None),
):
    logger.info(f"GET /sales/products/top n={n} year={year}")
    data = get_top_products(n=n, year=year, category=category)
    return {"success": True, "data": data}


@router.get("/payment-methods", summary="Sales breakdown by payment method")
async def payment_methods(
    year: Optional[int] = Query(None, ge=2000, le=2100),
):
    logger.info(f"GET /sales/payment-methods year={year}")
    data = get_payment_method_breakdown(year=year)
    return {"success": True, "data": data}


@router.get("/weekday-analysis", summary="Revenue & orders by day of week")
async def weekday_analysis(
    year: Optional[int] = Query(None, ge=2000, le=2100),
):
    logger.info(f"GET /sales/weekday-analysis year={year}")
    data = get_weekday_analysis(year=year)
    return {"success": True, "data": data}
