"""Datamodell och validering av en inkommande luftfuktighetsmätning."""
from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, Field, field_validator

from app.timestamps import parse_timestamp

EXPECTED_UNIT = "%"

# strict=True: siffror som text ("45") och true/false avvisas.
# allow_inf_nan=False: NaN och oändlighet avvisas.
Humidity = Annotated[
    float, Field(strict=True, allow_inf_nan=False, ge=0, le=100)
]


class HumidityMeasurement(BaseModel):
    device_id: str = Field(alias="deviceId")
    type: str
    location: str
    value: Humidity
    unit: str
    timestamp: datetime

    @field_validator("device_id", "type", "location")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be empty or only whitespace")
        return value.strip()

    @field_validator("unit")
    @classmethod
    def unit_must_be_percent(cls, value: str) -> str:
        if value != EXPECTED_UNIT:
            raise ValueError(f"must be '{EXPECTED_UNIT}' for humidity")
        return value

    @field_validator("timestamp", mode="before")
    @classmethod
    def timestamp_must_have_time_zone(cls, value: Any) -> datetime:
        if isinstance(value, datetime):
            if value.tzinfo is None:
                raise ValueError("must include a time zone")
            return value
        if not isinstance(value, str):
            raise ValueError("must be a string with date, time and time zone")
        return parse_timestamp(value)