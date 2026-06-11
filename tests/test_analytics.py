"""
tests/test_analytics.py — Analytics (chart) endpoint tests.
"""

import pytest


@pytest.mark.asyncio
async def test_all_charts(client):
    res = await client.get("/api/v1/analytics/charts/all")
    assert res.status_code == 200
    data = res.json()["data"]
    expected_keys = [
        "revenue_trend", "category_revenue", "region_pie",
        "profit_margin_heatmap", "top_products", "payment_methods",
        "customer_segments", "quarterly_comparison",
        "discount_impact", "yoy_growth",
    ]
    for k in expected_keys:
        assert k in data, f"Missing chart key: {k}"


@pytest.mark.asyncio
async def test_all_charts_with_year(client):
    res = await client.get("/api/v1/analytics/charts/all?year=2023")
    assert res.status_code == 200
    assert res.json()["success"] is True


@pytest.mark.asyncio
async def test_revenue_trend_chart(client):
    res = await client.get("/api/v1/analytics/charts/revenue-trend")
    assert res.status_code == 200
    data = res.json()["data"]
    assert "data" in data
    assert "layout" in data


@pytest.mark.asyncio
async def test_profit_heatmap_chart(client):
    res = await client.get("/api/v1/analytics/charts/profit-heatmap")
    assert res.status_code == 200
    assert res.json()["success"] is True


@pytest.mark.asyncio
async def test_top_products_chart(client):
    res = await client.get("/api/v1/analytics/charts/top-products?n=5")
    assert res.status_code == 200
    assert res.json()["success"] is True
