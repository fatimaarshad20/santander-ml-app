"""Black-box tests for the PHP REST API.

Runs against a live server. Set API_BASE_URL to point at it:
  - PHP API directly:            http://localhost:8000      (default)
  - Through the Angular/nginx UI: http://localhost:8080/api
"""

import os

import pytest
import requests

BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000").rstrip("/")
FEATURES = [f"var_{i}" for i in range(200)]
TIMEOUT = 60


def valid_payload(value=0.0):
    return {name: value for name in FEATURES}


def test_health_reports_model_loaded():
    r = requests.get(f"{BASE_URL}/health", timeout=TIMEOUT)
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["features"] == 200
    assert body["task"] == "classification"


def test_predict_returns_class_and_probabilities():
    r = requests.post(f"{BASE_URL}/predict", json=valid_payload(), timeout=TIMEOUT)
    assert r.status_code == 200
    body = r.json()
    assert body["prediction"] in (0, 1)
    probs = body["probabilities"]
    assert len(probs) == 2
    assert sum(probs) == pytest.approx(1.0, abs=1e-6)


def test_predict_rejects_missing_features():
    r = requests.post(f"{BASE_URL}/predict", json={"var_0": 1.0}, timeout=TIMEOUT)
    assert r.status_code == 400
    body = r.json()
    assert body["error"] == "Input schema mismatch"
    assert "var_1" in body["missing"]


def test_predict_rejects_non_object_json():
    r = requests.post(f"{BASE_URL}/predict", json=[1, 2, 3], timeout=TIMEOUT)
    assert r.status_code == 400


def test_unknown_endpoint_returns_404():
    r = requests.get(f"{BASE_URL}/does-not-exist", timeout=TIMEOUT)
    assert r.status_code == 404


def test_cors_preflight():
    r = requests.options(
        f"{BASE_URL}/predict",
        headers={"Origin": "http://example.com"},
        timeout=TIMEOUT,
    )
    assert r.status_code == 204
    assert r.headers.get("Access-Control-Allow-Origin") == "*"
    assert "POST" in r.headers.get("Access-Control-Allow-Methods", "")
