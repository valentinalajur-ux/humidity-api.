"""Logik för luftfuktighetsmätningar. Känner inte till HTTP."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models import HumidityMeasurement
    from app.repository import InMemoryHumidityRepository


class HumidityService:
    def __init__(self, repository: InMemoryHumidityRepository) -> None:
        self._repository = repository

    def save(self, measurement: HumidityMeasurement) -> HumidityMeasurement:
        # Mätningen är redan validerad av modellen när den kommer hit.
        self._repository.save(measurement)
        return measurement

    def get_latest(self) -> HumidityMeasurement | None:
        return self._repository.get_latest()
