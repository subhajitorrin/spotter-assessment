import hashlib
import requests
from django.core.cache import cache

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "SpotterWeatherTruckRouting/1.0"


class GeocodingError(Exception):
    """Raised when an address or location cannot be geocoded."""


def geocode_location(query: str) -> dict:
    """Geocode a location string to {lat, lon, display_name} using Nominatim."""
    cleaned = query.strip()
    if not cleaned:
        raise GeocodingError("Location query cannot be empty.")

    cache_key = f"geocode:{hashlib.md5(cleaned.lower().encode()).hexdigest()}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        response = requests.get(
            NOMINATIM_URL,
            params={"q": cleaned, "format": "json", "limit": 1},
            headers={"User-Agent": USER_AGENT},
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise GeocodingError(f"Geocoding service error for '{cleaned}': {exc}") from exc

    results = response.json()
    if not results:
        raise GeocodingError(f"Could not find location: '{cleaned}'")

    top = results[0]
    location = {
        "lat": float(top["lat"]),
        "lon": float(top["lon"]),
        "display_name": top.get("display_name", cleaned),
    }
    cache.set(cache_key, location, timeout=3600)
    return location
