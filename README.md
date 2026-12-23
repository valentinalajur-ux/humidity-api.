# Luftfuktighet inomhus – REST API (Python och FastAPI)

Individuell uppgift. Jag ansvarar för mätområdet **luftfuktighet inomhus**.
API:et körs självständigt, utan gruppens applikation. Data lagras i minnet.

## Installera och starta

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API:et körs på `http://127.0.0.1:8000`. Interaktiv dokumentation finns på `http://127.0.0.1:8000/docs`.

## Endpoints

| Metod | Adress | Beskrivning |
|---|---|---|
| POST | `/api/measurements/inside/humidity` | Tar emot en mätning |
| GET | `/api/measurements/inside/humidity` | Returnerar den senaste godkända mätningen |

### Indata (POST)

```json
{
  "deviceId": "humidity-inside-01",
  "type": "humidity",
  "location": "inside",
  "value": 45.5,
  "unit": "%",
  "timestamp": "2026-12-04 08:15 +01:00"
}
```

`timestamp` accepteras både som `2026-12-04 08:15 +01:00` och som ISO 8601 (`2026-12-04T08:15:00+01:00`, `...Z`). Tidszon är obligatorisk.

### Valideringsregler

- Alla sex fält är obligatoriska.
- `deviceId`, `type` och `location` får inte vara tomma eller bara blanksteg.
- `value` ska vara ett ändligt tal mellan 0 och 100 (gränserna ingår). Text, `true/false`, `null` och `NaN` avvisas.
- `unit` måste vara `%`.
- `timestamp` måste vara en giltig tidpunkt med tidszon.

### Svar

| Situation | Status | Innehåll |
|---|---|---|
| Godkänd mätning (POST) | 201 | Den sparade mätningen |
| Felaktig indata (POST) | 400 | `{"message": "Invalid measurement.", "errors": [{"field": "value", "message": "..."}]}` |
| Senaste mätningen finns (GET) | 200 | Mätningen |
| Ingen mätning mottagen (GET) | 404 | `{"message": "No humidity measurement has been received yet."}` |

Felaktig indata sparas inte och ersätter inte den senaste giltiga mätningen.

## Köra testerna

```bash
pytest -v
```

Varje test får en ny, tom repository via fixturen `client` i `tests/conftest.py`, så tester kan köras upprepade gånger och i valfri ordning.

Senaste körning: **60 passed**. En varning (`StarletteDeprecationWarning` om `httpx`) kommer från testbiblioteket och påverkar inte koden. Fullständig utskrift finns i docs/test-results.txt

## Krav, test och resultat

| Krav | Test (tests/) | Förväntat resultat | Faktiskt resultat |
|---|---|---|---|
| Giltig mätning | `test_api.py::test_valid_measurement_is_accepted_and_can_be_fetched` | 201, GET ger rätt uppgifter | Godkänt |
| Gränsvärden 0 och 100 | `test_values_inside_range_including_limits_are_accepted` | 201 | Godkänt |
| Senaste mätningen väljs | `test_latest_accepted_measurement_is_returned` | Sista godkända returneras | Godkänt |
| Obligatoriska fält | `test_missing_required_field_is_rejected` (ett fall per fält) | 400, inget sparas | Godkänt |
| Enhetsidentifierare | `test_empty_or_blank_device_id_is_rejected` | 400 för tom/blanksteg | Godkänt |
| Mätvärde | `test_invalid_value_is_rejected`, `test_nan_value_is_rejected` | 400 | Godkänt |
| Mätenhet | `test_wrong_unit_is_rejected` | 400 | Godkänt |
| Tidpunkt | `test_invalid_timestamp_or_missing_time_zone_is_rejected` | 400 | Godkänt |
| Tidsformat | `test_timestamp_formats_with_time_zone_are_accepted` | 201 | Godkänt |
| Ogiltig mätning ersätter inte senaste | `test_invalid_measurement_does_not_replace_latest` | Gamla värdet kvar | Godkänt |
| Ingen mätning | `test_get_without_measurement_returns_404_with_message` | 404 med meddelande | Godkänt |
| HTTP-svar och felinnehåll | `test_error_response_explains_what_is_wrong`, `test_broken_json_is_rejected_with_400` | Enligt tabellen ovan | Godkänt |
| Egen logik (enhetstester) | `test_timestamps.py`, `test_service.py` | Se testerna | Godkänt |

## Kodstruktur och designval

```
app/
  main.py          # skapar appen och gör felsvar läsbara
  router.py        # HTTP-lager: endpoints, statuskoder
  models.py        # datamodell och validering (Pydantic)
  timestamps.py    # tolkning av tidpunkt med tidszon
  service.py       # logik, känner inte till HTTP
  repository.py    # lagring av senaste mätningen i minnet
  dependencies.py  # dependency injection
tests/
```

- **Separation of concerns:** router hanterar HTTP, service logiken, repository lagringen och modellen valideringen.
- **Repository-mönster:** lagringen ligger bakom en liten klass, så den kan bytas mot en databas utan att router eller service ändras.
- **Dependency injection:** `Depends(get_service)` ger routern en service. I testerna ersätts repository med en ny, tom, vilket ger ett känt starttillstånd.
- **Validera vid gränsen:** all indata kontrolleras i modellen, så service och repository bara ser giltiga mätningar.

Flöde för en mätning: POST → Pydantic validerar (annars 400) → service → repository (senaste mätningen i minnet) → GET hämtar den.

## Användning av AI

Med hjälp av AI byggde jag alla filler och koder, ibland inträffades fel på strukturen och rättades, var noggrant och fick detaljera att det stämmer alla koder enligt uppgift. Tester utfördess manuellt. 

## Kända begränsningar

- Data finns bara i minnet och försvinner vid omstart.
- Bara den senaste mätningen sparas.
