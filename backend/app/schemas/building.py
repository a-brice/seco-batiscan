"""Building profile models (ported from notebook §0).

The internal `Building` dataclass (raw parse output holding a shapely footprint)
lives in `services/citygml.py` because it carries geometry that is not serialised.
`BuildingMetrics` below is the computed, API-facing profile.
"""

from pydantic import BaseModel


class BuildingMetrics(BaseModel):
    building_id: str
    footprint_area_m2: float
    perimeter_m: float
    compactness: float
    height_m: float | None = None
    volume_m3: float | None = None
    roof_area_m2: float | None = None
    estimated_storeys: int | None = None
    height_source: str
