"""
app/api/customers.py — Customer endpoints.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Path, Query

from app.services.customer_service import (
    get_customer_segments,
    get_top_customers,
    get_clv_scores,
    get_customer_detail,
    get_rfm_analysis,
)
from app.utils.logger import logger

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/segments", summary="Revenue & order summary by customer segment")
async def customer_segments():
    logger.info("GET /customers/segments")
    data = get_customer_segments()
    return {"success": True, "data": data}


@router.get("/top", summary="Top customers by total revenue")
async def top_customers(
    n: int = Query(20, ge=1, le=200),
    year: Optional[int] = Query(None, ge=2000, le=2100),
):
    logger.info(f"GET /customers/top n={n}")
    data = get_top_customers(n=n, year=year)
    return {"success": True, "data": data}


@router.get("/clv", summary="Customer Lifetime Value ranking")
async def clv_scores(
    n: int = Query(50, ge=1, le=500),
):
    logger.info(f"GET /customers/clv n={n}")
    data = get_clv_scores(n=n)
    return {"success": True, "data": data}


@router.get("/rfm", summary="RFM segmentation analysis")
async def rfm_analysis():
    logger.info("GET /customers/rfm")
    data = get_rfm_analysis()
    return {"success": True, "data": data}


@router.get("/{customer_id}", summary="Full profile & KPIs for a single customer")
async def customer_detail(
    customer_id: str = Path(..., description="Customer ID e.g. CUST00042"),
):
    logger.info(f"GET /customers/{customer_id}")
    data = get_customer_detail(customer_id)
    return {"success": True, "data": data}
