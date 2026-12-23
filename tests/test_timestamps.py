"""Enhetstester av parse_timestamp (ingen webbserver inblandad)."""
from datetime import datetime, timedelta, timezone

import pytest

from app.timestamps import parse_timestamp


def test_space_separated_format_with_offset():
    result = parse_timestamp("2026-12-04 08:15 +01:00")
    assert result == datetime(
        2026, 12, 4, 8, 15, tzinfo=timezone(timedelta(hours=1))
    )


def test_iso_format_with_z():
    assert parse_timestamp("2026-12-04T08:15:00Z").utcoffset() == timedelta(0)


def test_offset_without_colon():
    assert parse_timestamp("2026-12-04 08:15 +0100").utcoffset() == timedelta(hours=1)


@pytest.mark.parametrize(
    "text",
    ["", "hello", "2026-12-04 08:15", "2026-12-04T08:15:00", "2026-13-01 08:15 +01:00"],
)
def test_invalid_or_missing_time_zone_raises(text):
    with pytest.raises(ValueError):
        parse_timestamp(text)
