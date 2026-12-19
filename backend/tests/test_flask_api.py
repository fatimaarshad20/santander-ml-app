"""Tests for the original Flask backend, using Flask's built-in test client."""

import importlib.util
from pathlib import Path

import pytest

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"
FEATURES = [f"var_{i}" for i in range(200)]


@pytest.fixture(scope="module")
def client():
    spec = importlib.util.spec_from_file_location("santander_flask_app", APP_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.app.testing = True
    return module.app.test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok", "features": 200, "task": "classification"}


def test_predict(client):
    r = client.post("/predict", json={f: 0.0 for f in FEATURES})
    assert r.status_code == 200
    body = r.get_json()
    assert body["prediction"] in (0, 1)
    assert len(body["probabilities"]) == 2


def test_predict_rejects_missing_features(client):
    r = client.post("/predict", json={"var_0": 1.0})
    assert r.status_code == 400
    assert r.get_json()["error"] == "Input schema mismatch"
