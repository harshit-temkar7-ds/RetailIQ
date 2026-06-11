"""
app/schemas/customers.py — Pydantic models for customer endpoints.
"""

from __future__ import annotations

from pydantic import BaseModel


class CustomerProfile(BaseModel):
    customer_id: str
    name: str
    email: str
    age: int
    gender: str
    segment: str
    region: str
    city: str
    join_date: str

    model_config = {"from_attributes": True}


class CustomerKPI(BaseModel):
    customer_id: str
    name: str
    segment: str
    region: str
    total_orders: int
    total_revenue: float
    total_profit: float
    avg_order_value: float
    first_purchase: str
    last_purchase: str


class SegmentSummary(BaseModel):
    segment: str
    customer_count: int
    total_revenue: float
    total_orders: int
    avg_revenue_per_customer: float
    avg_order_value: float


class CustomerCLV(BaseModel):
    customer_id: str
    name: str
    segment: str
    clv_score: float
    total_revenue: float
    order_frequency: float
    avg_order_value: float
    tenure_days: int
