"""Dependency injection: en gemensam repository och en service per anrop."""
from functools import lru_cache

from fastapi import Depends

from app.repository import InMemoryHumidityRepository
from app.service import HumidityService


@lru_cache
def get_repository() -> InMemoryHumidityRepository:
    return InMemoryHumidityRepository()


def get_service(
    repository: InMemoryHumidityRepository = Depends(get_repository),
) -> HumidityService:
    return HumidityService(repository)