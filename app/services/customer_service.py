"""
app/services/customer_service.py — Customer analytics & segmentation logic.
"""

from __future__ import annotations

from typing import Optional
from datetime import datetime

import pandas as pd
import numpy as np

from app.services.data_loader import load_sales, load_customers
from app.utils.helpers import safe_divide
from app.utils.logger import logger


def get_customer_segments() -> list[dict]:
    logger.debug("Computing customer segment summary")
    df = load_sales()
    customers = load_customers()

    sales_grp = (
        df.groupby("customer_id")
        .agg(
            total_revenue=("revenue", "sum"),
            total_orders=("transaction_id", "count"),
            avg_order_value=("revenue", "mean"),
        )
        .reset_index()
    )

    merged = customers.merge(sales_grp, on="customer_id", how="left").fillna(0)

    seg_grp = (
        merged.groupby("segment")
        .agg(
            customer_count=("customer_id", "count"),
            total_revenue=("total_revenue", "sum"),
            total_orders=("total_orders", "sum"),
            avg_revenue_per_customer=("total_revenue", "mean"),
            avg_order_value=("avg_order_value", "mean"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )

    return [
        {
            "segment": row.segment,
            "customer_count": int(row.customer_count),
            "total_revenue": round(row.total_revenue, 2),
            "total_orders": int(row.total_orders),
            "avg_revenue_per_customer": round(row.avg_revenue_per_customer, 2),
            "avg_order_value": round(row.avg_order_value, 2),
        }
        for row in seg_grp.itertuples()
    ]


def get_top_customers(n: int = 20, year: Optional[int] = None) -> list[dict]:
    logger.debug(f"Top customers: n={n} year={year}")
    df = load_sales()
    customers = load_customers()

    if year:
        df = df[df["sale_year"] == year]

    grp = (
        df.groupby("customer_id")
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("transaction_id", "count"),
            avg_order_value=("revenue", "mean"),
            first_purchase=("sale_date", "min"),
            last_purchase=("sale_date", "max"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
        .head(n)
    )

    grp = grp.merge(customers[["customer_id", "name", "segment", "region"]], on="customer_id", how="left")

    records = []
    for row in grp.itertuples():
        records.append(
            {
                "customer_id": row.customer_id,
                "name": row.name,
                "segment": row.segment,
                "region": row.region,
                "total_orders": int(row.total_orders),
                "total_revenue": round(row.total_revenue, 2),
                "total_profit": round(row.total_profit, 2),
                "avg_order_value": round(row.avg_order_value, 2),
                "first_purchase": str(row.first_purchase)[:10],
                "last_purchase": str(row.last_purchase)[:10],
            }
        )
    return records


def get_clv_scores(n: int = 50) -> list[dict]:
    """Compute a simple Customer Lifetime Value score."""
    logger.debug("Computing CLV scores")
    df = load_sales()
    customers = load_customers()

    today = df["sale_date"].max()

    grp = (
        df.groupby("customer_id")
        .agg(
            total_revenue=("revenue", "sum"),
            total_orders=("transaction_id", "count"),
            first_purchase=("sale_date", "min"),
            last_purchase=("sale_date", "max"),
        )
        .reset_index()
    )
    grp["avg_order_value"] = grp["total_revenue"] / grp["total_orders"]
    grp["tenure_days"] = (today - grp["first_purchase"]).dt.days.clip(lower=1)
    grp["order_frequency"] = grp["total_orders"] / (grp["tenure_days"] / 30)  # orders/month
    # CLV = AOV × frequency × (tenure / 12)
    grp["clv_score"] = (
        grp["avg_order_value"] * grp["order_frequency"] * (grp["tenure_days"] / 365)
    )

    grp = grp.sort_values("clv_score", ascending=False).head(n)
    grp = grp.merge(customers[["customer_id", "name", "segment"]], on="customer_id", how="left")

    records = []
    for row in grp.itertuples():
        records.append(
            {
                "customer_id": row.customer_id,
                "name": row.name,
                "segment": row.segment,
                "clv_score": round(row.clv_score, 2),
                "total_revenue": round(row.total_revenue, 2),
                "order_frequency": round(row.order_frequency, 3),
                "avg_order_value": round(row.avg_order_value, 2),
                "tenure_days": int(row.tenure_days),
            }
        )
    return records


def get_customer_detail(customer_id: str) -> dict:
    logger.debug(f"Customer detail: {customer_id}")
    customers = load_customers()
    df = load_sales()

    cust = customers[customers["customer_id"] == customer_id]
    if cust.empty:
        from app.utils.exceptions import NotFoundError
        raise NotFoundError(f"Customer {customer_id!r} not found.")

    cust_row = cust.iloc[0]
    cust_sales = df[df["customer_id"] == customer_id]

    category_breakdown = (
        cust_sales.groupby("category")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .round(2)
        .to_dict()
    )

    return {
        "profile": {
            "customer_id": cust_row["customer_id"],
            "name": cust_row["name"],
            "email": cust_row["email"],
            "age": int(cust_row["age"]),
            "gender": cust_row["gender"],
            "segment": cust_row["segment"],
            "region": cust_row["region"],
            "city": cust_row["city"],
            "join_date": str(cust_row["join_date"])[:10],
        },
        "kpis": {
            "total_orders": int(len(cust_sales)),
            "total_revenue": round(float(cust_sales["revenue"].sum()), 2),
            "total_profit": round(float(cust_sales["profit"].sum()), 2),
            "avg_order_value": round(float(cust_sales["revenue"].mean()), 2) if len(cust_sales) else 0.0,
            "first_purchase": str(cust_sales["sale_date"].min())[:10] if len(cust_sales) else None,
            "last_purchase": str(cust_sales["sale_date"].max())[:10] if len(cust_sales) else None,
        },
        "category_breakdown": category_breakdown,
    }


def get_rfm_analysis() -> list[dict]:
    """RFM (Recency, Frequency, Monetary) segmentation."""
    logger.debug("Computing RFM analysis")
    df = load_sales()
    customers = load_customers()

    reference_date = df["sale_date"].max()

    rfm = (
        df.groupby("customer_id")
        .agg(
            recency=("sale_date", lambda x: (reference_date - x.max()).days),
            frequency=("transaction_id", "count"),
            monetary=("revenue", "sum"),
        )
        .reset_index()
    )

    # Score each dimension 1–5
    rfm["r_score"] = pd.qcut(rfm["recency"], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"], q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    def _label(score: int) -> str:
        if score >= 13:
            return "Champions"
        elif score >= 10:
            return "Loyal Customers"
        elif score >= 7:
            return "Potential Loyalists"
        elif score >= 5:
            return "At Risk"
        else:
            return "Lost"

    rfm["rfm_label"] = rfm["rfm_score"].apply(_label)
    rfm = rfm.merge(customers[["customer_id", "name", "segment"]], on="customer_id", how="left")
    rfm = rfm.sort_values("rfm_score", ascending=False).head(100)

    return [
        {
            "customer_id": row.customer_id,
            "name": row.name,
            "segment": row.segment,
            "recency_days": int(row.recency),
            "frequency": int(row.frequency),
            "monetary": round(row.monetary, 2),
            "r_score": int(row.r_score),
            "f_score": int(row.f_score),
            "m_score": int(row.m_score),
            "rfm_score": int(row.rfm_score),
            "rfm_label": row.rfm_label,
        }
        for row in rfm.itertuples()
    ]
