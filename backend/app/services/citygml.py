"""3D building profile from BATI3D CityGML LOD2.2 (ported from notebook §4).

From the .gml we derive: footprint, height (measuredHeight or z-amplitude), volume,
real 3D roof area (Newell) and estimated storeys. Surfaces in metres (EPSG:2169).
"""

import math
from dataclasses import dataclass
from pathlib import Path

from lxml import etree
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from ..config import get_settings
from ..core.geometry import extract_rings, polygon_area_3d, remove_ns, to_luref, GML_NS
from ..logger import get_logger
from ..schemas.building import BuildingMetrics

log = get_logger()

# Hardened parser: no entity resolution, no network access (XXE / billion-laughs
# defence). huge_tree allows the large per-commune CityGML files through.
_PARSER = etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True)


@dataclass
class Building:
    """Raw parse output (holds a shapely footprint; not an API model)."""

    bid: str
    footprint: Polygon | None
    roof_rings: list
    height_m: float | None
    height_source: str


def _measured_height(building) -> float | None:
    for node in building.iter():
        if remove_ns(node.tag) == "measuredHeight" and node.text:
            try:
                return float(node.text)
            except ValueError:
                return None
    return None


def parse_citygml(gml_path: str | Path) -> list[Building]:
    """Parse a CityGML LOD2 file into Building objects.

    Height comes from <measuredHeight> when present, otherwise from the vertical
    amplitude (z_max - z_min) of the building's surfaces.
    """
    log.info("Parsing CityGML: %s", gml_path)
    buildings: list[Building] = []

    tree = etree.parse(str(gml_path), parser=_PARSER)
    for element in tree.iter():
        if remove_ns(element.tag) != "Building":
            continue

        bid = element.get(f"{{{GML_NS}}}id") or f"bldg_{len(buildings)}"

        ground_polygons = [
            Polygon([(x, y) for x, y, _ in ring])
            for ring in extract_rings(element, "GroundSurface")
            if len(ring) >= 4
        ]
        ground_polygons = [p for p in ground_polygons if p.is_valid and p.area > 0]
        if len(ground_polygons) > 1:
            footprint = unary_union(ground_polygons)
        elif ground_polygons:
            footprint = ground_polygons[0]
        else:
            footprint = None

        height = _measured_height(element)
        height_source = "measuredHeight"
        if height is None:
            all_z = [
                z
                for kind in ("GroundSurface", "RoofSurface", "WallSurface")
                for ring in extract_rings(element, kind)
                for _, _, z in ring
            ]
            if all_z:
                height, height_source = max(all_z) - min(all_z), "z-range"
            else:
                height_source = "-"

        roof_rings = extract_rings(element, "RoofSurface")
        buildings.append(Building(bid, footprint, roof_rings, height, height_source))

    log.info("CityGML: %d batiments parses", len(buildings))
    return buildings


def profile_building(
    gml_path: str | Path,
    lon: float,
    lat: float,
    storey_height_m: float | None = None,
) -> BuildingMetrics | None:
    """Locate the building at (lon, lat) and compute its geometric metrics.

    Matching: the building whose footprint *contains* the point; failing that,
    the nearest footprint within 5 m (handles a geocode landing just outside a wall).
    """
    if storey_height_m is None:
        storey_height_m = get_settings().storey_height_m

    easting, northing = to_luref(lon, lat)
    point = Point(easting, northing)

    buildings = [b for b in parse_citygml(gml_path) if b.footprint]
    if not buildings:
        log.warning("Aucun batiment dans le fichier.")
        return None

    match = next((b for b in buildings if b.footprint.contains(point)), None)
    if match is None:
        nearest = min(buildings, key=lambda b: b.footprint.distance(point))
        if nearest.footprint.distance(point) <= 5.0:
            match = nearest
    if match is None:
        log.warning("Aucun batiment au point.")
        return None

    footprint = match.footprint
    area = float(footprint.area)
    perimeter = float(footprint.length)
    height = match.height_m

    compactness = round(4 * math.pi * area / perimeter**2, 3) if perimeter else 0.0
    roof_area = sum(polygon_area_3d(r) for r in match.roof_rings if len(r) >= 4) or None

    return BuildingMetrics(
        building_id=match.bid,
        footprint_area_m2=round(area, 1),
        perimeter_m=round(perimeter, 1),
        compactness=compactness,
        height_m=round(height, 1) if height else None,
        volume_m3=round(area * height, 1) if height else None,
        roof_area_m2=round(roof_area, 1) if roof_area else None,
        estimated_storeys=max(1, round(height / storey_height_m)) if height else None,
        height_source=match.height_source,
    )
