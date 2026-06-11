"""
app/services/sales_service.py — Sales analytics queries.
"""

from __future__ import annotations

from typing import Optional

import pandas as pd

from app.services.data_loader import load_sales
from app.utils.helpers import safe_divide
from app.utils.logger import logger


def _filter_sales(
    year: Optional[int] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
) -> pd.DataFrame:
    df = load_sales()
    if year:
        df = df[df["sale_year"] == year]
    if category:
        df = df[df["category"].str.lower() == category.lower()]
    if region:
        df = df[df["region"].str.lower() == region.lower()]
    return df


def get_sales_paginated(
    year: Optional[int] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> dict:
    logger.debug(f"Paginated sales: year={year} cat={category} region={region}")
    df = _filter_sales(year, category, region)

    total = len(df)
    start = (page - 1) * page_size
    end = start + page_size
    page_df = df.iloc[start:end].copy()
    page_df["sale_date"] = page_df["sale_date"].dt.strftime("%Y-%m-%d")

    return {
        "data": page_df.to_dict(orient="records"),
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_records": total,
            "total_pages": max(1, -(-total // page_size)),
        },
    }


def get_monthly_trends(
    year: Optional[int] = None,
    category: Optional[str] = None,
) -> list[dict]:
    logger.debug(f"Monthly trends: year={year} cat={category}")
    df = _filter_sales(year=year, category=category)

    grp = (
        df.groupby(["sale_year", "sale_month"])
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("transaction_id", "count"),
        )
        .reset_index()
        .sort_values(["sale_year", "sale_month"])
    )
    grp["avg_order_value"] = grp["total_revenue"] / grp["total_orders"]
    grp["profit_margin_pct"] = grp["total_profit"] / grp["total_revenue"] * 100

    import calendar
    records = []
    for row in grp.itertuples():
        records.append(
            {
                "year": int(row.sale_year),
                "month": int(row.sale_month),
                "period": f"{calendar.month_abbr[row.sale_month]} {row.sale_year}",
                "total_revenue": round(row.total_revenue, 2),
                "total_profit": round(row.total_profit, 2),
                "total_orders": int(row.total_orders),
                "avg_order_value": round(row.avg_order_value, 2),
                "profit_margin_pct": round(row.profit_margin_pct, 2),
            }
        )
    return records


def get_category_performance(year: Optional[int] = None) -> list[dict]:
    logger.debug(f"Category performance: year={year}")
    df = _filter_sales(year=year)
    total_rev = df["revenue"].sum()

    grp = (
        df.groupby("category")
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("transaction_id", "count"),
            total_quantity=("quantity", "sum"),
            avg_unit_price=("unit_price", "mean"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )
    grp["profit_margin_pct"] = grp["total_profit"] / grp["total_revenue"] * 100
    grp["revenue_share_pct"] = grp["total_revenue"] / total_rev * 100

    records = []
    for row in grp.itertuples():
        records.append(
            {
                "category": row.category,
                "total_revenue": round(row.total_revenue, 2),
                "total_profit": round(row.total_profit, 2),
                "total_orders": int(row.total_orders),
                "total_quantity": int(row.total_quantity),
                "avg_unit_price": round(row.avg_unit_price, 2),
                "profit_margin_pct": round(row.profit_margin_pct, 2),
                "revenue_share_pct": round(row.revenue_share_pct, 2),
            }
        )
    return records


def get_top_products(
    n: int = 10,
    year: Optional[int] = None,
    category: Optional[str] = None,
) -> list[dict]:
    logger.debug(f"Top products: n={n} year={year} cat={category}")
    df = _filter_sales(year=year, category=category)

    grp = (
        df.groupby(["product_name", "category"])
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("transaction_id", "count"),
            total_quantity=("quantity", "sum"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
        .head(n)
    )

    records = []
    for row in grp.itertuples():
        records.append(
            {
                "product_name": row.product_name,
                "category": row.category,
                "total_revenue": round(row.total_revenue, 2),
                "total_profit": round(row.total_profit, 2),
                "total_orders": int(row.total_orders),
                "total_quantity": int(row.total_quantity),
            }
        )
    return records


def get_payment_method_breakdown(year: Optional[int] = None) -> list[dict]:
    logger.debug(f"Payment breakdown: year={year}")
    df = _filter_sales(year=year)
    total = len(df)

    grp = (
        df.groupby("payment_method")
        .agg(
            total_revenue=("revenue", "sum"),
            total_orders=("transaction_id", "count"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )

    records = []
    for row in grp.itertuples():
        records.append(
            {
                "payment_method": row.payment_method,
                "total_revenue": round(row.total_revenue, 2),
                "total_orders": int(row.total_orders),
                "order_share_pct": round(safe_divide(row.total_orders * 100, total), 2),
            }
        )
    return records


def get_weekday_analysis(year: Optional[int] = None) -> list[dict]:
    logger.debug("Weekday analysis")
    df = _filter_sales(year=year)
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    grp = (
        df.groupby("sale_day_of_week")
        .agg(
            total_revenue=("revenue", "sum"),
            total_orders=("transaction_id", "count"),
            avg_order_value=("revenue", "mean"),
        )
        .reset_index()
    )
    grp["day_order"] = grp["sale_day_of_week"].map({d: i for i, d in enumerate(order)})
    grp = grp.sort_values("day_order")

    return [
        {
            "day": row.sale_day_of_week,
            "total_revenue": round(row.total_revenue, 2),
            "total_orders": int(row.total_orders),
            "avg_order_value": round(row.avg_order_value, 2),
        }
        for row in grp.itertuples()
    ]
