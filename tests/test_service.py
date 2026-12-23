"""Enhetstester av service och repository (ingen HTTP)."""
from app.models import HumidityMeasurement
from app.repository import InMemoryHumidityRepository
from app.service import HumidityService
from tests.conftest import valid_payload


def make_service():
    return HumidityService(InMemoryHumidityRepository())


def make_measurement(**changes):
    return HumidityMeasurement(**valid_payload(**changes))


def test_get_latest_is_none_when_nothing_saved():
    assert make_service().get_latest() is None


def test_get_latest_returns_last_saved():
    service = make_service()
    service.save(make_measurement(value=10))
    service.save(make_measurement(value=20))
    assert service.get_latest().value == 20


def test_services_with_separate_repositories_do_not_share_state():
    first, second = make_service(), make_service()
    first.save(make_measurement())
    assert second.get_latest() is None