"""
app/schemas/kpi.py — Pydantic models for KPI endpoints.
"""

from __future__ import annotations

from pydantic import BaseModel


class OverallKPI(BaseModel):
    total_revenue: float
    total_profit: float
    total_orders: int
    total_customers: int
    avg_order_value: float
    overall_profit_margin_pct: float
    total_quantity_sold: int
    total_discount_given: float
    return_rate_pct: float


class YearlyKPI(BaseModel):
    year: int
    total_revenue: float
    total_profit: float
    total_orders: int
    avg_order_value: float
    profit_margin_pct: float
    revenue_growth_pct: float


class QuarterlyKPI(BaseModel):
    year: int
    quarter: int
    label: str
    total_revenue: float
    total_profit: float
    total_orders: int
    avg_order_value: float
