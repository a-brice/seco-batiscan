"""GET /building — geocode + cadastre + 3D profile only (no rules)."""

from fastapi import APIRouter, Query
from pydantic import BaseModel

from ..api.deps import SettingsDep
from ..schemas.address import GeocodeResult
from ..schemas.building import BuildingMetrics
from ..schemas.parcel import Parcel
from ..services import citygml, geocoding, wms

router = APIRouter(tags=["building"])


class BuildingResponse(BaseModel):
    geocode: GeocodeResult
    parcelle_pcn: Parcel | None = None
    bati3d: BuildingMetrics | None = None


@router.get("/building", response_model=BuildingResponse)
def get_building(
    settings: SettingsDep,
    address: str = Query(..., examples=["10, Rue de Luxembourg, 8077 Bertrange, Luxembourg"]),
) -> BuildingResponse:
    geo = geocoding.geocode(address)
    parcel = wms.get_feature_info(settings.parcel_layer, geo.easting, geo.northing)
    metrics = citygml.profile_building(settings.gml_path, geo.lon, geo.lat)
    return BuildingResponse(geocode=geo, parcelle_pcn=parcel, bati3d=metrics)
