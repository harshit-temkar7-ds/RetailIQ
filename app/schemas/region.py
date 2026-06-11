"""
app/schemas/region.py — Pydantic models for region endpoints.
"""

from __future__ import annotations

from pydantic import BaseModel


class RegionSummary(BaseModel):
    region: str
    total_revenue: float
    total_profit: float
    total_orders: int
    total_customers: int
    avg_order_value: float
    profit_margin_pct: float
    revenue_share_pct: float


class CitySummary(BaseModel):
    city: str
    region: str
    total_revenue: float
    total_orders: int
    avg_order_value: float


class RegionCategoryBreakdown(BaseModel):
    region: str
    category: str
    total_revenue: float
    total_orders: int
    profit_margin_pct: float
