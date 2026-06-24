"""API exception types and their handlers."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class BatiScanError(Exception):
    """Base application error carrying an HTTP status code."""

    status_code = 500

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)


class AddressNotFound(BatiScanError):
    status_code = 404


class BuildingNotFound(BatiScanError):
    status_code = 404


class DataSourceError(BatiScanError):
    """An upstream public service (geocoder, WMS) was unavailable."""

    status_code = 502


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(BatiScanError)
    async def _handle(_: Request, exc: BatiScanError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
