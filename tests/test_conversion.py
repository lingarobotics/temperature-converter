from fastapi.testclient import TestClient
import pytest

from app.main import app, convert_temperature, Unit

client = TestClient(app)

@pytest.mark.parametrize(
    ("value", "source", "target", "expected"),
    [
        (0, Unit.celsius, Unit.fahrenheit, 32.0),
        (100, Unit.celsius, Unit.fahrenheit, 212.0),
        (32, Unit.fahrenheit, Unit.celsius, 0.0),
        (273.15, Unit.kelvin, Unit.celsius, 0.0),
        (0, Unit.celsius, Unit.kelvin, 273.15),
        (300, Unit.kelvin, Unit.fahrenheit, 80.33),
    ],
)
def test_conversion_values(value, source, target, expected):
    assert convert_temperature(value, source, target) == expected

def test_health_and_version_endpoints():
    assert client.get("/health/live").json()["status"] == "UP"
    assert client.get("/health/ready").json()["status"] == "UP"
    assert client.get("/version").json()["application"] == "temperature-converter"

def test_api_conversion():
    response = client.post("/api/v1/convert", json={
        "value": 100, "from_unit": "celsius", "to_unit": "fahrenheit"
    })
    assert response.status_code == 200
    assert response.json()["output"] == {"value": 212.0, "unit": "fahrenheit"}

def test_rejects_below_absolute_zero():
    response = client.post("/api/v1/convert", json={
        "value": -1, "from_unit": "kelvin", "to_unit": "celsius"
    })
    assert response.status_code == 422

def test_rejects_unknown_unit():
    response = client.post("/api/v1/convert", json={
        "value": 10, "from_unit": "rankine", "to_unit": "celsius"
    })
    assert response.status_code == 422
