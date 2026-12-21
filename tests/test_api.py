from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
COORDS = [0.5, 0.8] * 21


def test_home():
    assert client.get("/").status_code == 200


def test_health():
    with patch("app.main.get_model"):
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "UP"


def test_prediction():
    with patch("app.main.get_model") as model:
        model.return_value.predict.return_value = ["A"]
        response = client.post("/predict", json={"coords": COORDS})
    assert response.status_code == 200
    assert response.json()["letter"] == "A"


def test_invalid_data():
    assert client.post("/predict", json={}).status_code == 422


def test_wrong_length():
    response = client.post("/predict", json={"coords": [0.1, 0.2]})
    assert response.status_code == 422


def test_metrics():
    assert client.get("/metrics").status_code == 200
