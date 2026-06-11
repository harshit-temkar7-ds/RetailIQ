"""
tests/test_regions.py — Region endpoint tests.
"""

import pytest


@pytest.mark.asyncio
async def test_region_summary(client):
    res = await client.get("/api/v1/regions")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0
    assert "region" in data[0]
    assert "revenue_share_pct" in data[0]


@pytest.mark.asyncio
async def test_city_summary(client):
    res = await client.get("/api/v1/regions/cities")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0
    assert "city" in data[0]


@pytest.mark.asyncio
async def test_city_summary_with_region(client):
    res = await client.get("/api/v1/regions/cities?region=South")
    assert res.status_code == 200
    data = res.json()["data"]
    for row in data:
        assert row["region"] == "South"


@pytest.mark.asyncio
async def test_region_category_breakdown(client):
    res = await client.get("/api/v1/regions/category-breakdown")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0
    assert "category" in data[0]


@pytest.mark.asyncio
async def test_region_trend_valid(client):
    res = await client.get("/api/v1/regions/South/trend")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0
    assert "period" in data[0]


@pytest.mark.asyncio
async def test_region_trend_invalid(client):
    res = await client.get("/api/v1/regions/Atlantis/trend")
    assert res.status_code == 404
