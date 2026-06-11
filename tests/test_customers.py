"""
tests/test_customers.py — Customer endpoint tests.
"""

import pytest


@pytest.mark.asyncio
async def test_customer_segments(client):
    res = await client.get("/api/v1/customers/segments")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0
    assert "segment" in data[0]
    assert "customer_count" in data[0]


@pytest.mark.asyncio
async def test_top_customers(client):
    res = await client.get("/api/v1/customers/top?n=10")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) <= 10


@pytest.mark.asyncio
async def test_clv_scores(client):
    res = await client.get("/api/v1/customers/clv?n=20")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) <= 20
    if data:
        assert "clv_score" in data[0]


@pytest.mark.asyncio
async def test_rfm_analysis(client):
    res = await client.get("/api/v1/customers/rfm")
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) > 0
    if data:
        assert "rfm_label" in data[0]
        assert "rfm_score" in data[0]


@pytest.mark.asyncio
async def test_customer_detail_valid(client):
    # Get a valid customer_id first
    top_res = await client.get("/api/v1/customers/top?n=1")
    customer_id = top_res.json()["data"][0]["customer_id"]

    res = await client.get(f"/api/v1/customers/{customer_id}")
    assert res.status_code == 200
    body = res.json()
    assert "profile" in body["data"]
    assert "kpis" in body["data"]
    assert "category_breakdown" in body["data"]


@pytest.mark.asyncio
async def test_customer_detail_not_found(client):
    res = await client.get("/api/v1/customers/CUST_INVALID_999")
    assert res.status_code == 404
