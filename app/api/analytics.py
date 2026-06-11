"""
app/api/analytics.py — Plotly chart endpoints for front-end consumption.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Query

from app.services.analytics_service import (
    get_all_charts,
    revenue_trend_chart,
    category_revenue_chart,
    region_pie_chart,
    profit_margin_heatmap,
    top_products_chart,
    payment_method_chart,
    customer_segment_chart,
    quarterly_comparison_chart,
    discount_impact_chart,
    yoy_growth_chart,
)
from app.utils.logger import logger

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/charts/all", summary="All Plotly charts in a single request")
async def all_charts(year: Optional[int] = Query(None, ge=2000, le=2100)):
    logger.info(f"GET /analytics/charts/all year={year}")
    return {"success": True, "data": get_all_charts(year=year)}


@router.get("/charts/revenue-trend", summary="Monthly revenue & profit trend (bar+line)")
async def chart_revenue_trend(year: Optional[int] = Query(None, ge=2000, le=2100)):
    return {"success": True, "data": revenue_trend_chart(year)}


@router.get("/charts/category-revenue", summary="Revenue by category (horizontal bar)")
async def chart_category_revenue(year: Optional[int] = Query(None, ge=2000, le=2100)):
    return {"success": True, "data": category_revenue_chart(year)}


@router.get("/charts/region-pie", summary="Region revenue share (donut)")
async def chart_region_pie(year: Optional[int] = Query(None, ge=2000, le=2100)):
    return {"success": True, "data": region_pie_chart(year)}


@router.get("/charts/profit-heatmap", summary="Profit margin heatmap — region × category")
async def chart_profit_heatmap():
    return {"success": True, "data": profit_margin_heatmap()}


@router.get("/charts/top-products", summary="Top-N products by revenue (bar)")
async def chart_top_products(
    n: int = Query(10, ge=1, le=50),
    year: Optional[int] = Query(None, ge=2000, le=2100),
):
    return {"success": True, "data": top_products_chart(n=n, year=year)}


@router.get("/charts/payment-methods", summary="Orders by payment method (donut)")
async def chart_payment_methods(year: Optional[int] = Query(None, ge=2000, le=2100)):
    return {"success": True, "data": payment_method_chart(year)}


@router.get("/charts/customer-segments", summary="Revenue & orders by customer segment")
async def chart_customer_segments():
    return {"success": True, "data": customer_segment_chart()}


@router.get("/charts/quarterly-comparison", summary="Quarterly revenue side-by-side by year")
async def chart_quarterly_comparison():
    return {"success": True, "data": quarterly_comparison_chart()}


@router.get("/charts/discount-impact", summary="Discount level vs orders and margin")
async def chart_discount_impact():
    return {"success": True, "data": discount_impact_chart()}


@router.get("/charts/yoy-growth", summary="Year-over-year monthly revenue comparison")
async def chart_yoy_growth():
    return {"success": True, "data": yoy_growth_chart()}
