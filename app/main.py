from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.router import router

app = FastAPI(title="Indoor humidity API")
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    """Gör felsvaret läsbart: 400 med fält och förklaring."""
    errors = []
    for error in exc.errors():
        field = ".".join(str(part) for part in error["loc"] if part != "body")
        message = error["msg"].removeprefix("Value error, ")
        errors.append({"field": field or "body", "message": message})
    return JSONResponse(
        status_code=400,
        content={"message": "Invalid measurement.", "errors": errors},
    )