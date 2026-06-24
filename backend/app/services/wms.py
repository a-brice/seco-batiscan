"""WMS cadastre access (ported from notebook §2-3).

Layer discovery (GetCapabilities) and parcel lookup (GetFeatureInfo) against the
ACT Open Data WMS.
"""

import xml.etree.ElementTree as ET

import requests
from defusedxml.ElementTree import fromstring as safe_fromstring
from defusedxml.ElementTree import ParseError as SafeParseError

from ..config import get_settings
from ..logger import get_logger
from ..schemas.parcel import Parcel

log = get_logger()


def list_wms_layers() -> list[dict]:
    settings = get_settings()
    log.info("Fetching WMS GetCapabilities from %s", settings.wms_url)
    try:
        r = requests.get(
            settings.wms_url,
            params={"SERVICE": "WMS", "REQUEST": "GetCapabilities", "VERSION": "1.1.1"},
            timeout=settings.http_timeout,
        )
        r.raise_for_status()
        root = safe_fromstring(r.content)
    except (requests.RequestException, ET.ParseError, SafeParseError) as e:
        log.warning("GetCapabilities unavailable: %s", e)
        return []

    out = []
    for lay in root.iter("Layer"):
        name = lay.find("Name")
        if name is None or not name.text:
            continue
        title = lay.find("Title")
        out.append(
            {
                "name": name.text.strip(),
                "title": title.text.strip() if title is not None and title.text else "",
                "queryable": lay.get("queryable") == "1",
            }
        )
    log.info("Discovered %d WMS layers", len(out))
    return out


def _parse_gml(content: bytes) -> dict | None:
    """Flatten a GetFeatureInfo GML response into a {tag: text} dict."""
    try:
        root = safe_fromstring(content)
    except (ET.ParseError, SafeParseError):
        return None

    props: dict[str, str] = {}
    for el in root.iter():
        txt, tag = (el.text or "").strip(), el.tag.split("}")[-1]
        if txt and tag not in ("boundedBy", "Box", "coordinates", "coord"):
            props.setdefault(tag, txt)
    return props or None


def get_feature_info(
    layer: str, easting: float, northing: float, half: float = 15.0
) -> Parcel | None:
    """Query the WMS at a LUREF point and return the feature attributes."""
    if not layer:
        return None
    settings = get_settings()
    log.info("GetFeatureInfo layer=%s easting=%.1f northing=%.1f", layer, easting, northing)
    w = h = 101
    params = {
        "SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetFeatureInfo",
        "SRS": "EPSG:2169",
        "BBOX": f"{easting - half},{northing - half},{easting + half},{northing + half}",
        "WIDTH": w, "HEIGHT": h, "LAYERS": layer, "QUERY_LAYERS": layer,
        "X": w // 2, "Y": h // 2, "FEATURE_COUNT": 10,
    }
    try:
        r = requests.get(settings.wms_url, params=params, timeout=settings.http_timeout)
        if r.status_code == 200 and r.content:
            props = _parse_gml(r.content)
            return Parcel(**props) if props else None
    except requests.RequestException:
        pass

    log.info("GetFeatureInfo no result for layer=%s", layer)
    return None
