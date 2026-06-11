"""
tests/test_kpi.py — KPI endpoint tests (requires seeded database).
"""

import pytest


@pytest.mark.asyncio
async def test_kpi_overview(client):
    res = await client.get("/api/v1/kpi/overview")
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    d = body["data"]
    assert "total_revenue" in d
    assert "total_orders" in d
    assert "overall_profit_margin_pct" in d
    assert d["total_revenue"] > 0
    assert d["total_orders"] > 0


@pytest.mark.asyncio
async def test_kpi_yearly(client):
    res = await client.get("/api/v1/kpi/yearly")
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    data = body["data"]
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "year" in data[0]
    assert "total_revenue" in data[0]


@pytest.mark.asyncio
async def test_kpi_quarterly(client):
    res = await client.get("/api/v1/kpi/quarterly")
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    data = body["data"]
    assert isinstance(data, list)
    assert "quarter" in data[0]
    assert "label" in data[0]
