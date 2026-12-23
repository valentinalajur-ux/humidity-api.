"""Lagring av den senaste mätningen i minnet."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models import HumidityMeasurement


class InMemoryHumidityRepository:
    def __init__(self) -> None:
        self._latest: HumidityMeasurement | None = None

    def save(self, measurement: HumidityMeasurement) -> None:
        self._latest = measurement

    def get_latest(self) -> HumidityMeasurement | None:
        return self._latest
