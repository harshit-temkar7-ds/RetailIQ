"""
tests/test_health.py — Health endpoint tests.
"""

import pytest


@pytest.mark.asyncio
async def test_health_ok(client):
    res = await client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "healthy"
    assert "version" in body
    assert "uptime_seconds" in body


@pytest.mark.asyncio
async def test_readiness(client):
    res = await client.get("/api/v1/health/ready")
    assert res.status_code == 200
    body = res.json()
    assert "status" in body
    assert "database_exists" in body


@pytest.mark.asyncio
async def test_info(client):
    res = await client.get("/info")
    assert res.status_code == 200
    body = res.json()
    assert "endpoints" in body


@pytest.mark.asyncio
async def test_dashboard_html(client):
    res = await client.get("/")
    assert res.status_code in (200, 404)
