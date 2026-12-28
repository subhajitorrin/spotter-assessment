import hashlib
import polyline
import requests
from django.core.cache import cache

OSRM_ROUTE_URL = "https://router.project-osrm.org/route/v1/driving"
METERS_PER_MILE = 1609.344


class RoutingError(Exception):
    """Raised when routes cannot be fetched from the routing API."""


def fetch_routes(origin: dict, destination: dict, max_routes: int = 3) -> list[dict]:
    """Fetch up to `max_routes` driving routes between origin and destination using OSRM."""
    # Format coordinates as "lon,lat;lon,lat" (OSRM expects longitude first)
    coords_str = f"{origin['lon']},{origin['lat']};{destination['lon']},{destination['lat']}"
    cache_key = f"osrm:{hashlib.md5(coords_str.encode()).hexdigest()}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    # Request up to `max_routes` alternative driving routes with full polyline geometry
    url = f"{OSRM_ROUTE_URL}/{coords_str}"
    try:
        response = requests.get(
            url,
            params={
                "alternatives": max_routes,
                "overview": "full",
                "geometries": "polyline",
                "steps": "false",
            },
            timeout=15,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RoutingError(f"Routing service error: {exc}") from exc

    data = response.json()
    if data.get("code") != "Ok" or not data.get("routes"):
        raise RoutingError(data.get("message", "No routes found between origin and destination."))

    # Decode each route's polyline into (lat, lon) points and convert meters to miles
    routes = []
    for idx, route in enumerate(data["routes"][:max_routes]):
        decoded_coords = polyline.decode(route["geometry"])
        routes.append({
            "route_index": idx + 1,
            "distance_miles": round(route["distance"] / METERS_PER_MILE, 2),
            "duration_seconds": round(route["duration"]),
            "coordinates": decoded_coords,  # list of (lat, lon) tuples
        })

    cache.set(cache_key, routes, timeout=1800)
    # Example output:
    # [
    #     {
    #         "route_index": 1,
    #         "distance_miles": 184.84,
    #         "duration_seconds": 13389,
    #         "coordinates": [(41.87556, -87.62435), (41.87531, -87.62435), ...],
    #     }
    # ]
    return routes
