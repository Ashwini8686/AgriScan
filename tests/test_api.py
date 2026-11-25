from pathlib import Path
from fastapi.testclient import TestClient
from api import app

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[1]


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["features"] == 16


def test_healthy_apple_prediction():
    image = ROOT / "sample_images" / "healthy_apple.jpg"
    with image.open("rb") as f:
        response = client.post(
            "/api/predict",
            files={"file": ("healthy_apple.jpg", f, "image/jpeg")}
        )

    assert response.status_code == 200
    data = response.json()
    assert data["prediction"] == "Healthy"
    assert len(data["features"][0]) == 16


def test_apple_scab_prediction():
    image = ROOT / "sample_images" / "apple_scab.jpg"
    with image.open("rb") as f:
        response = client.post(
            "/api/predict",
            files={"file": ("apple_scab.jpg", f, "image/jpeg")}
        )

    assert response.status_code == 200
    data = response.json()
    assert data["prediction"] == "Apple Scab"
    assert len(data["features"][0]) == 16


def test_cors_preflight():
    response = client.options(
        "/api/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET"
        }
    )

    assert response.status_code == 200
    assert response.headers.get(
        "access-control-allow-origin"
    ) == "http://localhost:5173"
