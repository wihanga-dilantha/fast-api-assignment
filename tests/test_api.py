#!/usr/bin/env python3
"""
Integration tests for the Market Data API.

Requirements:
    pip install pytest httpx

Usage:
    # Start the server first:
    uvicorn app.main:app --reload

    # Then run tests:
    pytest test_api.py -v
"""

import time

import httpx
import pytest

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="module")
def client():
    """Shared HTTP client for all tests."""
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as c:
        yield c


# ---------------------------------------------------------------------------
# Root
# ---------------------------------------------------------------------------

class TestRoot:
    def test_root_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_root_returns_json(self, client):
        response = client.get("/")
        assert response.headers["content-type"].startswith("application/json")
        assert response.json() is not None


# ---------------------------------------------------------------------------
# Annual data
# ---------------------------------------------------------------------------

class TestAnnualData:
    def test_ibm_2005_returns_200(self, client):
        response = client.get("/symbols/IBM/annual/2005")
        assert response.status_code == 200

    def test_ibm_2005_has_required_fields(self, client):
        response = client.get("/symbols/IBM/annual/2005")
        data = response.json()
        assert "high" in data
        assert "low" in data
        assert "volume" in data

    def test_ibm_2005_high_above_low(self, client):
        response = client.get("/symbols/IBM/annual/2005")
        data = response.json()
        assert float(data["high"]) >= float(data["low"])

    def test_ibm_2005_volume_is_positive(self, client):
        response = client.get("/symbols/IBM/annual/2005")
        data = response.json()
        assert int(data["volume"]) > 0


# ---------------------------------------------------------------------------
# Caching
# ---------------------------------------------------------------------------

class TestCaching:
    def test_cached_response_is_fast(self, client):
        
        client.get("/symbols/IBM/annual/2005")

        # Cached call should be noticeably faster than the cold timeout
        start = time.perf_counter()
        response = client.get("/symbols/IBM/annual/2005")
        elapsed = time.perf_counter() - start

        assert response.status_code == 200
        assert elapsed < 1.0, f"Cached response took {elapsed:.3f}s — expected < 1s"

    def test_cached_response_matches_original(self, client):
        first = client.get("/symbols/IBM/annual/2005").json()
        second = client.get("/symbols/IBM/annual/2005").json()
        assert first == second


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------

class TestErrorHandling:
    def test_invalid_year_returns_error_status(self, client):
        response = client.get("/symbols/IBM/annual/999")
        assert response.status_code in (400, 404, 422)

    def test_invalid_year_returns_json_error(self, client):
        response = client.get("/symbols/IBM/annual/999")
        body = response.json()

        assert "detail" in body or "error" in body or "message" in body
