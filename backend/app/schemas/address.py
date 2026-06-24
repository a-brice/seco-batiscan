from pydantic import BaseModel, Field


class AddressIn(BaseModel):
    address: str = Field(..., examples=["10, Rue de Luxembourg, 8077 Bertrange, Luxembourg"])


class GeocodeResult(BaseModel):
    address: str
    easting: float
    northing: float
    lon: float
    lat: float
    ratio: float | None = None
    accuracy: int | None = None
    details: dict = {}
