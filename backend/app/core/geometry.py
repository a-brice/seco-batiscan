"""Geometry helpers for CityGML parsing (ported from notebook §4).

The BATI3D CityGML in LUREF (EPSG:2169) stores positions as (northing, easting, z);
ring extraction swaps the first two values back to (x=easting, y=northing) so the
coordinates match the convention expected by shapely and pyproj.
"""

import numpy as np
from pyproj import Transformer

GML_NS = "http://www.opengis.net/gml"

_TO_LUREF = Transformer.from_crs("EPSG:4326", "EPSG:2169", always_xy=True)


def to_luref(lon: float, lat: float) -> tuple[float, float]:
    """WGS84 (lon, lat) -> LUREF (easting, northing)."""
    return _TO_LUREF.transform(lon, lat)


def remove_ns(tag: str) -> str:
    """Strip the XML namespace: '{http://...}Building' -> 'Building'."""
    return tag.rsplit("}", 1)[-1]


def polygon_area_3d(ring: list) -> float:
    """Area of a (near-)planar polygon in 3D space.

    Vector-area formula  A = 0.5 * |sum(v_i x v_i+1)|  (Newell's method),
    robust for inclined roof pitches where a flat 2D projection would
    under-estimate the real surface.
    """
    pts = np.asarray(ring, dtype=float)
    area_vector = np.cross(pts, np.roll(pts, -1, axis=0)).sum(axis=0)
    return 0.5 * float(np.linalg.norm(area_vector))


def extract_rings(building, surface_kind: str) -> list:
    """All coordinate rings of a CityGML surface kind for one <Building>.

    surface_kind is one of 'GroundSurface', 'RoofSurface', 'WallSurface'.
    Each ring is a list of (easting, northing, height) points.
    """
    rings = []
    for surface in building.iter():
        if remove_ns(surface.tag) != surface_kind:
            continue
        for node in surface.iter():
            if remove_ns(node.tag) != "posList" or not node.text:
                continue
            dim = int(node.get("srsDimension", "3"))
            values = [float(v) for v in node.text.split()]
            ring = []
            for i in range(0, len(values) - dim + 1, dim):
                northing, easting = values[i], values[i + 1]
                height = values[i + 2] if dim >= 3 else 0.0
                ring.append((easting, northing, height))
            rings.append(ring)
    return rings
