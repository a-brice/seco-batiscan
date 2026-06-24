"""Address geocoding via the ACT geocoder (ported from notebook §1)."""

import requests

from ..config import get_settings
from ..core.errors import AddressNotFound, DataSourceError
from ..logger import get_logger
from ..schemas.address import GeocodeResult

log = get_logger()

COUNTRY_TOKENS = {"luxembourg", "lëtzebuerg", "letzebuerg", "luxbg", "lu", "luxemburg"}


def normalize_address(address: str) -> str:
    """Drop a trailing country token without breaking streets like 'Rue de Luxembourg'."""
    parts = [p.strip() for p in address.split(",") if p.strip()]
    if len(parts) >= 2 and parts[-1].lower() in COUNTRY_TOKENS:
        has_zip = any(
            any(len(t) == 4 and t.isdigit() for t in seg.split()) for seg in parts[:-1]
        )
        if has_zip:
            log.info("Token pays retiré : %r", parts.pop())
    return ", ".join(parts)


def geocode(address: str) -> GeocodeResult:
    """Address -> LUREF (EPSG:2169) + WGS84 lon/lat.

    Raises AddressNotFound if no match, DataSourceError if the geocoder fails.
    """
    settings = get_settings()
    query = normalize_address(address)
    log.info("Geocoding address: %s", query)
    try:
        r = requests.get(
            settings.geocode_url,
            params={"queryString": query},
            timeout=settings.http_timeout,
        )
        r.raise_for_status()
        results = r.json().get("results") or []
    except requests.RequestException as e:
        log.error("Geocoding failed: %s", e)
        raise DataSourceError(f"Geocoder unavailable: {e}")
    except ValueError as e:
        raise DataSourceError(f"Geocoder returned invalid JSON: {e}")

    if not results:
        raise AddressNotFound(f"No geocoding result for {query!r}")

    b = results[0]
    lon, lat = b["geomlonlat"]["coordinates"]
    log.info(
        "Geocoded → easting=%.1f northing=%.1f ratio=%s accuracy=%s",
        b["easting"], b["northing"], b.get("ratio"), b.get("accuracy"),
    )
    return GeocodeResult(
        address=b.get("address", query),
        easting=b["easting"],
        northing=b["northing"],
        lon=lon,
        lat=lat,
        ratio=b.get("ratio"),
        accuracy=b.get("accuracy"),
        details=b.get("AddressDetails", {}),
    )
