from datetime import datetime, timedelta
from math import asin, cos, radians, sin, sqrt

EARTH_RADIUS_MILES = 3958.7613


def _haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Fast great-circle distance between two (lat, lon) points in miles."""
    d_lat = radians(lat2 - lat1)
    d_lon = radians(lon2 - lon1)
    a = sin(d_lat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lon / 2) ** 2
    return 2 * EARTH_RADIUS_MILES * asin(sqrt(a))


def sample_checkpoints(
    coordinates: list[tuple[float, float]],
    total_distance_miles: float,
    total_duration_seconds: int,
    departure_time: datetime,
    interval_miles: int = 25,
) -> list[dict]:
    """Sample checkpoints every `interval_miles` along a route and compute ETAs."""
    if not coordinates:
        return []

    safe_total_dist = max(total_distance_miles, 0.01)

    def make_checkpoint(idx: int, lat: float, lon: float, dist_miles: float) -> dict:
        fraction = min(dist_miles / safe_total_dist, 1.0)
        eta = departure_time + timedelta(seconds=fraction * total_duration_seconds)
        return {
            "index": idx,
            "lat": round(lat, 5),
            "lon": round(lon, 5),
            "distance_miles": round(dist_miles, 2),
            "eta": eta.isoformat(),
        }

    checkpoints = [make_checkpoint(0, coordinates[0][0], coordinates[0][1], 0.0)]
    cumulative_miles = 0.0
    next_target_miles = float(interval_miles)

    for i in range(1, len(coordinates)):
        prev_lat, prev_lon = coordinates[i - 1]
        curr_lat, curr_lon = coordinates[i]
        seg_miles = _haversine_miles(prev_lat, prev_lon, curr_lat, curr_lon)

        if seg_miles <= 0:
            continue

        while cumulative_miles + seg_miles >= next_target_miles:
            overshoot = next_target_miles - cumulative_miles
            ratio = overshoot / seg_miles
            interp_lat = prev_lat + ratio * (curr_lat - prev_lat)
            interp_lon = prev_lon + ratio * (curr_lon - prev_lon)
            checkpoints.append(
                make_checkpoint(len(checkpoints), interp_lat, interp_lon, next_target_miles)
            )
            next_target_miles += interval_miles

        cumulative_miles += seg_miles

    last_lat, last_lon = coordinates[-1]
    if checkpoints[-1]["distance_miles"] < total_distance_miles - 0.5:
        checkpoints.append(
            make_checkpoint(len(checkpoints), last_lat, last_lon, total_distance_miles)
        )

    return checkpoints
