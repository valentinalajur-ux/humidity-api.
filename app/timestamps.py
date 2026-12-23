"""Parsning av tidpunkter. Kräver alltid tidszon."""
import re
from datetime import datetime

_PATTERN = re.compile(
    r"^(\d{4}-\d{2}-\d{2})[T ]"
    r"(\d{2}:\d{2}(?::\d{2}(?:\.\d{3}(?:\d{3})?)?)?)"
    r"\s*(Z|[+-]\d{2}:?\d{2})$"
)

_HELP = (
    "must be a date and time with a time zone, "
    "e.g. '2026-12-04 08:15 +01:00' or '2026-12-04T08:15:00Z'"
)


def parse_timestamp(text: str) -> datetime:
    """Tar emot '2026-12-04 08:15 +01:00' och ISO 8601 ('T' och Z/+01:00).

    Ger ValueError om texten saknar tidszon eller inte är en giltig tidpunkt.
    """
    match = _PATTERN.match(text.strip())
    if not match:
        raise ValueError(_HELP)

    date_part, time_part, zone = match.groups()
    if zone == "Z":
        zone = "+00:00"
    elif ":" not in zone:
        zone = zone[:3] + ":" + zone[3:]

    try:
        return datetime.fromisoformat(f"{date_part}T{time_part}{zone}")
    except ValueError as error:
        raise ValueError("is not a valid date and time") from error