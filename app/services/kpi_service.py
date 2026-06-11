"""
app/services/kpi_service.py — Computes high-level KPIs.
"""

from __future__ import annotations

from app.services.data_loader import load_sales, load_customers
from app.utils.helpers import safe_divide, pct_change
from app.utils.logger import logger


def get_overall_kpis() -> dict:
    logger.debug("Computing overall KPIs")
    df = load_sales()
    customers = load_customers()

    total_revenue = float(df["revenue"].sum())
    total_profit = float(df["profit"].sum())
    total_orders = int(len(df))
    total_customers = int(customers["customer_id"].nunique())
    avg_order_value = safe_divide(total_revenue, total_orders)
    profit_margin = safe_divide(total_profit * 100, total_revenue)
    total_qty = int(df["quantity"].sum())
    total_discount = float(df["discount_amount"].sum())
    return_rate = safe_divide(df["return_flag"].sum() * 100, total_orders)

    return {
        "total_revenue": round(total_revenue, 2),
        "total_profit": round(total_profit, 2),
        "total_orders": total_orders,
        "total_customers": total_customers,
        "avg_order_value": round(avg_order_value, 2),
        "overall_profit_margin_pct": round(profit_margin, 2),
        "total_quantity_sold": total_qty,
        "total_discount_given": round(total_discount, 2),
        "return_rate_pct": round(return_rate, 2),
    }


def get_yearly_kpis() -> list[dict]:
    logger.debug("Computing yearly KPIs")
    df = load_sales()

    grp = (
        df.groupby("sale_year")
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("transaction_id", "count"),
        )
        .reset_index()
        .sort_values("sale_year")
    )
    grp["avg_order_value"] = grp["total_revenue"] / grp["total_orders"]
    grp["profit_margin_pct"] = grp["total_profit"] / grp["total_revenue"] * 100
    grp["revenue_growth_pct"] = grp["total_revenue"].pct_change() * 100

    records = []
    for row in grp.itertuples():
        records.append(
            {
                "year": int(row.sale_year),
                "total_revenue": round(row.total_revenue, 2),
                "total_profit": round(row.total_profit, 2),
                "total_orders": int(row.total_orders),
                "avg_order_value": round(row.avg_order_value, 2),
                "profit_margin_pct": round(row.profit_margin_pct, 2),
                "revenue_growth_pct": round(row.revenue_growth_pct if row.revenue_growth_pct == row.revenue_growth_pct else 0.0, 2),
            }
        )
    return records


def get_quarterly_kpis() -> list[dict]:
    logger.debug("Computing quarterly KPIs")
    df = load_sales()

    grp = (
        df.groupby(["sale_year", "sale_quarter"])
        .agg(
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("transaction_id", "count"),
        )
        .reset_index()
        .sort_values(["sale_year", "sale_quarter"])
    )
    grp["avg_order_value"] = grp["total_revenue"] / grp["total_orders"]

    records = []
    for row in grp.itertuples():
        records.append(
            {
                "year": int(row.sale_year),
                "quarter": int(row.sale_quarter),
                "label": f"Q{row.sale_quarter} {row.sale_year}",
                "total_revenue": round(row.total_revenue, 2),
                "total_profit": round(row.total_profit, 2),
                "total_orders": int(row.total_orders),
                "avg_order_value": round(row.avg_order_value, 2),
            }
        )
    return records
