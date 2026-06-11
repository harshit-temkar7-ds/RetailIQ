"""
app/services/region_service.py — Regional analytics.
"""

from __future__ import annotations

from typing import Optional

from app.services.data_loader import load_sales, load_customers
from app.utils.helpers import safe_divide
from app.utils.logger import logger


def get_region_summary() -> list[dict]:
    logger.debug("Computing region summary")
    df = load_sales()
    customers = load_customers()
    total_rev = float(df["revenue"].sum())

    # unique customers per region from customers table
    cust_region = customers.groupby("region")["customer_id"].nunique().reset_index()
    cust_region.columns = ["region", "total_customers"]

    grp = (
        df.groupby("region")
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("transaction_id", "count"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )
    grp = grp.merge(cust_region, on="region", how="left")
    grp["avg_order_value"] = grp["total_revenue"] / grp["total_orders"]
    grp["profit_margin_pct"] = grp["total_profit"] / grp["total_revenue"] * 100
    grp["revenue_share_pct"] = grp["total_revenue"] / total_rev * 100

    return [
        {
            "region": row.region,
            "total_revenue": round(row.total_revenue, 2),
            "total_profit": round(row.total_profit, 2),
            "total_orders": int(row.total_orders),
            "total_customers": int(row.total_customers),
            "avg_order_value": round(row.avg_order_value, 2),
            "profit_margin_pct": round(row.profit_margin_pct, 2),
            "revenue_share_pct": round(row.revenue_share_pct, 2),
        }
        for row in grp.itertuples()
    ]


def get_city_summary(region: Optional[str] = None, top_n: int = 20) -> list[dict]:
    logger.debug(f"City summary: region={region}")
    df = load_sales()
    if region:
        df = df[df["region"].str.lower() == region.lower()]

    grp = (
        df.groupby(["city", "region"])
        .agg(
            total_revenue=("revenue", "sum"),
            total_orders=("transaction_id", "count"),
            avg_order_value=("revenue", "mean"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
        .head(top_n)
    )

    return [
        {
            "city": row.city,
            "region": row.region,
            "total_revenue": round(row.total_revenue, 2),
            "total_orders": int(row.total_orders),
            "avg_order_value": round(row.avg_order_value, 2),
        }
        for row in grp.itertuples()
    ]


def get_region_category_breakdown() -> list[dict]:
    logger.debug("Region × category breakdown")
    df = load_sales()

    grp = (
        df.groupby(["region", "category"])
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("transaction_id", "count"),
        )
        .reset_index()
        .sort_values(["region", "total_revenue"], ascending=[True, False])
    )
    grp["profit_margin_pct"] = grp["total_profit"] / grp["total_revenue"] * 100

    return [
        {
            "region": row.region,
            "category": row.category,
            "total_revenue": round(row.total_revenue, 2),
            "total_orders": int(row.total_orders),
            "profit_margin_pct": round(row.profit_margin_pct, 2),
        }
        for row in grp.itertuples()
    ]


def get_region_monthly_trend(region: str) -> list[dict]:
    logger.debug(f"Region monthly trend: {region}")
    df = load_sales()
    df = df[df["region"].str.lower() == region.lower()]

    if df.empty:
        from app.utils.exceptions import NotFoundError
        raise NotFoundError(f"Region {region!r} not found.")

    import calendar
    grp = (
        df.groupby(["sale_year", "sale_month"])
        .agg(
            total_revenue=("revenue", "sum"),
            total_orders=("transaction_id", "count"),
        )
        .reset_index()
        .sort_values(["sale_year", "sale_month"])
    )

    return [
        {
            "period": f"{calendar.month_abbr[int(row.sale_month)]} {int(row.sale_year)}",
            "year": int(row.sale_year),
            "month": int(row.sale_month),
            "total_revenue": round(row.total_revenue, 2),
            "total_orders": int(row.total_orders),
        }
        for row in grp.itertuples()
    ]
