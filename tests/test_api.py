"""Tester av endpointen (HTTP-svar, innehåll och vilken mätning som returneras)."""
import pytest

from tests.conftest import valid_payload

URL = "/api/measurements/inside/humidity"
REQUIRED_FIELDS = ["deviceId", "type", "location", "value", "unit", "timestamp"]


def test_valid_measurement_is_accepted_and_can_be_fetched(client):
    response = client.post(URL, json=valid_payload())
    assert response.status_code == 201

    latest = client.get(URL)
    assert latest.status_code == 200
    body = latest.json()
    assert body["deviceId"] == "humidity-inside-01"
    assert body["value"] == 45.5
    assert body["unit"] == "%"
    assert body["timestamp"] == "2026-12-04T08:15:00+01:00"


@pytest.mark.parametrize("value", [0, 100, 0.0, 100.0, 55])
def test_values_inside_range_including_limits_are_accepted(client, value):
    assert client.post(URL, json=valid_payload(value=value)).status_code == 201
    assert client.get(URL).json()["value"] == value


def test_latest_accepted_measurement_is_returned(client):
    client.post(URL, json=valid_payload(value=30))
    client.post(URL, json=valid_payload(value=60))
    assert client.get(URL).json()["value"] == 60


def test_get_without_measurement_returns_404_with_message(client):
    response = client.get(URL)
    assert response.status_code == 404
    assert response.json() == {
        "message": "No humidity measurement has been received yet."
    }


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
def test_missing_required_field_is_rejected(client, field):
    payload = valid_payload()
    del payload[field]

    response = client.post(URL, json=payload)

    assert response.status_code == 400
    assert response.json()["errors"][0]["field"] == field
    assert client.get(URL).status_code == 404  # inget sparades


@pytest.mark.parametrize("device_id", ["", "   ", "\t"])
def test_empty_or_blank_device_id_is_rejected(client, device_id):
    response = client.post(URL, json=valid_payload(deviceId=device_id))
    assert response.status_code == 400
    assert response.json()["errors"][0]["field"] == "deviceId"


@pytest.mark.parametrize(
    "value", [-0.1, -1, 100.1, 150, "abc", "45", None, True, [], {}]
)
def test_invalid_value_is_rejected(client, value):
    response = client.post(URL, json=valid_payload(value=value))
    assert response.status_code == 400
    assert response.json()["errors"][0]["field"] == "value"


def test_nan_value_is_rejected(client):
    raw = (
        '{"deviceId": "d1", "type": "humidity", "location": "inside", '
        '"value": NaN, "unit": "%", "timestamp": "2026-12-04 08:15 +01:00"}'
    )
    response = client.post(
        URL, content=raw, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400
    assert response.json()["errors"][0]["field"] == "value"


@pytest.mark.parametrize("unit", ["C", "°C", "hPa", "", "percent", " % "])
def test_wrong_unit_is_rejected(client, unit):
    response = client.post(URL, json=valid_payload(unit=unit))
    assert response.status_code == 400
    assert response.json()["errors"][0]["field"] == "unit"


@pytest.mark.parametrize(
    "timestamp",
    [
        "not a date",
        "",
        "2026-13-45 99:99 +01:00",
        "2026-12-04 08:15",  # utan tidszon
        "2026-12-04T08:15:00",  # utan tidszon
        "2026-12-04",
        12345,
        None,
    ],
)
def test_invalid_timestamp_or_missing_time_zone_is_rejected(client, timestamp):
    response = client.post(URL, json=valid_payload(timestamp=timestamp))
    assert response.status_code == 400
    assert response.json()["errors"][0]["field"] == "timestamp"


@pytest.mark.parametrize(
    "timestamp, expected",
    [
        ("2026-12-04 08:15 +01:00", "2026-12-04T08:15:00+01:00"),
        ("2026-12-04T08:15:00+01:00", "2026-12-04T08:15:00+01:00"),
        ("2026-12-04T07:15:00Z", "2026-12-04T07:15:00Z"),
    ],
)
def test_timestamp_formats_with_time_zone_are_accepted(client, timestamp, expected):
    assert client.post(URL, json=valid_payload(timestamp=timestamp)).status_code == 201
    assert client.get(URL).json()["timestamp"] == expected


def test_invalid_measurement_does_not_replace_latest(client):
    client.post(URL, json=valid_payload(value=45))

    bad = client.post(URL, json=valid_payload(value=150, deviceId="other"))

    assert bad.status_code == 400
    latest = client.get(URL).json()
    assert latest["value"] == 45
    assert latest["deviceId"] == "humidity-inside-01"


def test_error_response_explains_what_is_wrong(client):
    response = client.post(URL, json=valid_payload(value=150))
    body = response.json()
    assert body["message"] == "Invalid measurement."
    assert body["errors"][0]["field"] == "value"
    assert body["errors"][0]["message"]  # begriplig text finns


def test_broken_json_is_rejected_with_400(client):
    response = client.post(
        URL, content="{not json", headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400


def test_each_test_starts_with_empty_state(client):
    # Beroende av att tidigare tester inte lämnar kvar data.
    assert client.get(URL).status_code == 404