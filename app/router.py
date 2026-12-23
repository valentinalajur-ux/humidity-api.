"""HTTP-lager: POST och GET för luftfuktighet inomhus."""
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.dependencies import get_service
from app.models import HumidityMeasurement
from app.service import HumidityService

router = APIRouter(
    prefix="/api/measurements/inside/humidity", tags=["Humidity inside"]
)

NO_MEASUREMENT = {"message": "No humidity measurement has been received yet."}


@router.post(
    "",
    status_code=201,
    response_model=HumidityMeasurement,
    summary="Receive a humidity measurement",
    responses={400: {"description": "Invalid measurement, nothing is saved"}},
)
def post_measurement(
    measurement: HumidityMeasurement,
    service: HumidityService = Depends(get_service),
):
    return service.save(measurement)


@router.get(
    "",
    response_model=HumidityMeasurement,
    summary="Get the latest humidity measurement",
    responses={404: {"description": "No measurement has been received yet"}},
)
def get_latest(service: HumidityService = Depends(get_service)):
    latest = service.get_latest()
    if latest is None:
        return JSONResponse(status_code=404, content=NO_MEASUREMENT)
    return latest