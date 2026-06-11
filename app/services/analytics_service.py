"""
app/services/analytics_service.py — Plotly chart generation for the dashboard.
"""

from __future__ import annotations

from typing import Optional
import json

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

from app.services.data_loader import load_sales, load_customers
from app.utils.logger import logger

# Colour palette
PALETTE = px.colors.qualitative.Set2
PRIMARY = "#2563EB"
SUCCESS = "#16A34A"
WARNING = "#D97706"
DANGER = "#DC2626"

_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", size=13, color="#1F2937"),
    margin=dict(l=50, r=30, t=50, b=50),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)


def _fig_json(fig: go.Figure) -> dict:
    return json.loads(fig.to_json())


def revenue_trend_chart(year: Optional[int] = None) -> dict:
    logger.debug("Generating revenue trend chart")
    df = load_sales()
    if year:
        df = df[df["sale_year"] == year]

    import calendar
    grp = (
        df.groupby(["sale_year", "sale_month"])
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
        .reset_index()
        .sort_values(["sale_year", "sale_month"])
    )
    grp["period"] = grp.apply(
        lambda r: f"{calendar.month_abbr[int(r.sale_month)]} {int(r.sale_year)}", axis=1
    )

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=grp["period"], y=grp["revenue"], name="Revenue",
               marker_color=PRIMARY, opacity=0.85),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(x=grp["period"], y=grp["profit"], name="Profit",
                   mode="lines+markers", line=dict(color=SUCCESS, width=2.5)),
        secondary_y=True,
    )
    fig.update_layout(title="Monthly Revenue & Profit Trend", **_LAYOUT)
    fig.update_yaxes(title_text="Revenue ($)", secondary_y=False)
    fig.update_yaxes(title_text="Profit ($)", secondary_y=True)
    return _fig_json(fig)


def category_revenue_chart(year: Optional[int] = None) -> dict:
    logger.debug("Generating category revenue chart")
    df = load_sales()
    if year:
        df = df[df["sale_year"] == year]

    grp = (
        df.groupby("category")
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("transaction_id", "count"))
        .reset_index()
        .sort_values("revenue", ascending=True)
    )

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=grp["category"], x=grp["revenue"],
        orientation="h", name="Revenue",
        marker_color=PALETTE[:len(grp)],
        text=grp["revenue"].apply(lambda v: f"${v/1e6:.2f}M"),
        textposition="outside",
    ))
    fig.update_layout(title="Revenue by Category", xaxis_title="Revenue ($)", **_LAYOUT)
    return _fig_json(fig)


def region_pie_chart(year: Optional[int] = None) -> dict:
    logger.debug("Generating region pie chart")
    df = load_sales()
    if year:
        df = df[df["sale_year"] == year]

    grp = df.groupby("region")["revenue"].sum().reset_index()

    fig = go.Figure(go.Pie(
        labels=grp["region"], values=grp["revenue"],
        hole=0.45, marker_colors=PALETTE,
        textinfo="label+percent",
    ))
    fig.update_layout(title="Revenue Share by Region", **_LAYOUT)
    return _fig_json(fig)


def profit_margin_heatmap() -> dict:
    logger.debug("Generating profit margin heatmap")
    df = load_sales()

    pivot = (
        df.groupby(["region", "category"])["profit_margin"]
        .mean()
        .reset_index()
        .pivot(index="region", columns="category", values="profit_margin")
    )

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale="RdYlGn",
        text=[[f"{v:.1f}%" for v in row] for row in pivot.values],
        texttemplate="%{text}",
        colorbar=dict(title="Margin %"),
    ))
    fig.update_layout(title="Profit Margin % — Region × Category", **_LAYOUT)
    return _fig_json(fig)


def top_products_chart(n: int = 10, year: Optional[int] = None) -> dict:
    logger.debug(f"Generating top products chart n={n}")
    df = load_sales()
    if year:
        df = df[df["sale_year"] == year]

    grp = (
        df.groupby(["product_name", "category"])["revenue"]
        .sum()
        .reset_index()
        .sort_values("revenue", ascending=False)
        .head(n)
        .sort_values("revenue", ascending=True)
    )

    fig = px.bar(
        grp, y="product_name", x="revenue", color="category",
        orientation="h", color_discrete_sequence=PALETTE,
        title=f"Top {n} Products by Revenue",
        labels={"product_name": "Product", "revenue": "Revenue ($)"},
        text_auto=".2s",
    )
    fig.update_layout(**_LAYOUT)
    return _fig_json(fig)


def payment_method_chart(year: Optional[int] = None) -> dict:
    logger.debug("Generating payment method chart")
    df = load_sales()
    if year:
        df = df[df["sale_year"] == year]

    grp = df.groupby("payment_method")["transaction_id"].count().reset_index()
    grp.columns = ["payment_method", "orders"]

    fig = go.Figure(go.Pie(
        labels=grp["payment_method"], values=grp["orders"],
        hole=0.4, marker_colors=PALETTE,
        textinfo="label+percent",
    ))
    fig.update_layout(title="Orders by Payment Method", **_LAYOUT)
    return _fig_json(fig)


def customer_segment_chart() -> dict:
    logger.debug("Generating customer segment chart")
    df = load_sales()
    customers = load_customers()

    merged = df.merge(customers[["customer_id", "segment"]], on="customer_id", how="left")
    grp = (
        merged.groupby("segment")
        .agg(revenue=("revenue", "sum"), orders=("transaction_id", "count"))
        .reset_index()
    )

    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=("Revenue by Segment", "Orders by Segment"),
                        specs=[[{"type": "pie"}, {"type": "pie"}]])
    fig.add_trace(go.Pie(labels=grp["segment"], values=grp["revenue"],
                         marker_colors=PALETTE, hole=0.4, textinfo="label+percent"), 1, 1)
    fig.add_trace(go.Pie(labels=grp["segment"], values=grp["orders"],
                         marker_colors=PALETTE, hole=0.4, textinfo="label+percent"), 1, 2)
    fig.update_layout(title="Customer Segment Breakdown", **_LAYOUT)
    return _fig_json(fig)


def quarterly_comparison_chart() -> dict:
    logger.debug("Generating quarterly comparison chart")
    df = load_sales()

    grp = (
        df.groupby(["sale_year", "sale_quarter"])["revenue"]
        .sum()
        .reset_index()
    )
    grp["quarter_label"] = "Q" + grp["sale_quarter"].astype(str)

    fig = px.bar(
        grp, x="quarter_label", y="revenue", color="sale_year",
        barmode="group", color_discrete_sequence=PALETTE,
        title="Quarterly Revenue Comparison by Year",
        labels={"quarter_label": "Quarter", "revenue": "Revenue ($)", "sale_year": "Year"},
        text_auto=".2s",
    )
    fig.update_layout(**_LAYOUT)
    return _fig_json(fig)


def discount_impact_chart() -> dict:
    logger.debug("Generating discount impact chart")
    df = load_sales()

    bins = [0, 5, 10, 15, 20, 25, 30, 100]
    labels = ["0%", "5%", "10%", "15%", "20%", "25%", "30%+"]
    df["discount_bin"] = pd.cut(df["discount_pct"], bins=bins, labels=labels, right=False)

    grp = (
        df.groupby("discount_bin", observed=True)
        .agg(
            avg_revenue=("revenue", "mean"),
            avg_profit_margin=("profit_margin", "mean"),
            orders=("transaction_id", "count"),
        )
        .reset_index()
    )

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=grp["discount_bin"].astype(str), y=grp["orders"],
               name="Orders", marker_color=PRIMARY, opacity=0.8),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(x=grp["discount_bin"].astype(str), y=grp["avg_profit_margin"],
                   name="Avg Margin %", mode="lines+markers",
                   line=dict(color=DANGER, width=2.5)),
        secondary_y=True,
    )
    fig.update_layout(title="Discount Level Impact on Orders & Profit Margin", **_LAYOUT)
    fig.update_yaxes(title_text="Order Count", secondary_y=False)
    fig.update_yaxes(title_text="Avg Profit Margin %", secondary_y=True)
    return _fig_json(fig)


def yoy_growth_chart() -> dict:
    logger.debug("Generating YoY growth chart")
    df = load_sales()
    import calendar

    grp = (
        df.groupby(["sale_year", "sale_month"])["revenue"]
        .sum()
        .reset_index()
        .sort_values(["sale_year", "sale_month"])
    )
    grp["month_name"] = grp["sale_month"].apply(lambda m: calendar.month_abbr[m])

    fig = go.Figure()
    for year, g in grp.groupby("sale_year"):
        fig.add_trace(go.Scatter(
            x=g["month_name"], y=g["revenue"],
            mode="lines+markers", name=str(year),
        ))
    fig.update_layout(
        title="Year-over-Year Monthly Revenue",
        xaxis_title="Month",
        yaxis_title="Revenue ($)",
        **_LAYOUT,
    )
    return _fig_json(fig)


def get_all_charts(year: Optional[int] = None) -> dict:
    """Return all chart payloads in one call."""
    return {
        "revenue_trend": revenue_trend_chart(year),
        "category_revenue": category_revenue_chart(year),
        "region_pie": region_pie_chart(year),
        "profit_margin_heatmap": profit_margin_heatmap(),
        "top_products": top_products_chart(year=year),
        "payment_methods": payment_method_chart(year),
        "customer_segments": customer_segment_chart(),
        "quarterly_comparison": quarterly_comparison_chart(),
        "discount_impact": discount_impact_chart(),
        "yoy_growth": yoy_growth_chart(),
    }
