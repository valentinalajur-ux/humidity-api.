import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_repository
from app.main import app
from app.repository import InMemoryHumidityRepository


@pytest.fixture
def client():
    """Varje test får en ny, tom repository, så tester påverkar inte varandra."""
    repository = InMemoryHumidityRepository()
    app.dependency_overrides[get_repository] = lambda: repository
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def valid_payload(**changes):
    payload = {
        "deviceId": "humidity-inside-01",
        "type": "humidity",
        "location": "inside",
        "value": 45.5,
        "unit": "%",
        "timestamp": "2026-12-04 08:15 +01:00",
    }
    payload.update(changes)
    return payload