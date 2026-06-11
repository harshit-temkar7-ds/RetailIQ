"""
app/schemas/sales.py — Pydantic models for sales endpoints.
"""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class SaleRecord(BaseModel):
    transaction_id: str
    customer_id: str
    product_name: str
    category: str
    quantity: int
    unit_price: float
    revenue: float
    discount_pct: float
    net_revenue: float
    profit: float
    profit_margin: float
    payment_method: str
    region: str
    city: str
    sale_date: str
    sale_year: int
    sale_month: int
    sale_quarter: int
    return_flag: int

    model_config = {"from_attributes": True}


class MonthlySalesTrend(BaseModel):
    year: int
    month: int
    period: str
    total_revenue: float
    total_profit: float
    total_orders: int
    avg_order_value: float
    profit_margin_pct: float


class CategoryPerformance(BaseModel):
    category: str
    total_revenue: float
    total_profit: float
    total_orders: int
    total_quantity: int
    avg_unit_price: float
    profit_margin_pct: float
    revenue_share_pct: float


class TopProduct(BaseModel):
    product_name: str
    category: str
    total_revenue: float
    total_profit: float
    total_orders: int
    total_quantity: int


class SalesFilters(BaseModel):
    year: Optional[int] = Field(None, ge=2000, le=2100)
    category: Optional[str] = None
    region: Optional[str] = None
    page: int = Field(1, ge=1)
    page_size: int = Field(50, ge=1, le=500)
