"""
tests/test_sales.py — Sales endpoint tests.
"""

import pytest


@pytest.mark.asyncio
async def test_sales_list_default(client):
    res = await client.get("/api/v1/sales")
    assert res.status_code == 200
    body = res.json()
    assert "data" in body
    assert "pagination" in body
    assert body["pagination"]["page"] == 1


@pytest.mark.asyncio
async def test_sales_list_with_year_filter(client):
    res = await client.get("/api/v1/sales?year=2023")
    assert res.status_code == 200
    body = res.json()
    for row in body["data"]:
        assert row["sale_year"] == 2023


@pytest.mark.asyncio
async def test_sales_list_pagination(client):
    res = await client.get("/api/v1/sales?page=2&page_size=10")
    assert res.status_code == 200
    body = res.json()
    assert len(body["data"]) <= 10
    assert body["pagination"]["page"] == 2


@pytest.mark.asyncio
async def test_monthly_trends(client):
    res = await client.get("/api/v1/sales/trends/monthly")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0
    assert "period" in data[0]
    assert "total_revenue" in data[0]


@pytest.mark.asyncio
async def test_categories(client):
    res = await client.get("/api/v1/sales/categories")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0
    assert "category" in data[0]
    assert "profit_margin_pct" in data[0]


@pytest.mark.asyncio
async def test_top_products(client):
    res = await client.get("/api/v1/sales/products/top?n=5")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) <= 5


@pytest.mark.asyncio
async def test_payment_methods(client):
    res = await client.get("/api/v1/sales/payment-methods")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0


@pytest.mark.asyncio
async def test_weekday_analysis(client):
    res = await client.get("/api/v1/sales/weekday-analysis")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 7
